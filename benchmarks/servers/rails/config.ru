require "rails"
require "action_controller/railtie"
require "digest/sha1"
require "base64"

STATIC_DIR = ENV.fetch("BENCH_STATIC_DIR", "")

class BenchApp < Rails::Application
  config.root = __dir__
  config.api_only = true
  config.eager_load = true
  config.consider_all_requests_local = false
  config.secret_key_base = "uplift_rails_benchmark_secret_key_base_0123456789abcdef"
  config.logger = Logger.new(IO::NULL)
  config.log_level = :fatal
  config.hosts.clear

  routes.append do
    get "/health", to: "bench#health"
    get "/api/json", to: "bench#api_json"
    get "/api/users/:id", to: "bench#user"
    get "/static/*filepath", to: "bench#static_file", format: false
    get "/events", to: "bench#events"
    get "/ws", to: "bench#ws"
  end
end

class BenchController < ActionController::API
  def health
    render json: '{"status":"ok","server":"rails"}'
  end

  def api_json
    render json: '{"message":"Hello from rails","framework":"rails","zeroCopy":false}'
  end

  def user
    id = params[:id].to_s
    fmt = (params[:format] || "full").to_s
    render json: "{\"id\":\"#{id}\",\"name\":\"user-#{id}\",\"format\":\"#{fmt}\",\"ok\":true}"
  end

  def static_file
    rel = params[:filepath].to_s
    full = File.expand_path(File.join(STATIC_DIR, rel))
    if !full.start_with?(File.expand_path(STATIC_DIR)) || !File.file?(full)
      head :not_found
      return
    end
    send_file full, type: "application/octet-stream", disposition: "inline"
  end

  def events
    cnt = (params[:count] || 10).to_i
    cnt = 10 if cnt <= 0 || cnt > 10000
    response.headers["Content-Type"] = "text/event-stream"
    response.headers["Cache-Control"] = "no-cache"
    buf = String.new(capacity: cnt * 64)
    1.upto(cnt) do |i|
      buf << "id: #{i}\nevent: tick\ndata: {\"seq\":#{i},\"topic\":\"tick\"}\n\n"
    end
    render plain: buf, content_type: "text/event-stream"
  end

  def ws
    key = request.headers["HTTP_SEC_WEBSOCKET_KEY"].to_s.strip
    hijack = request.env["rack.hijack"]
    if key.empty? || !hijack
      head :bad_request
      return
    end
    accept = Base64.strict_encode64(Digest::SHA1.digest("#{key}258EAFA5-E914-47DA-95CA-C5AB0DC85B11"))
    io = hijack.call
    io.write("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: #{accept}\r\n\r\n")
    io.flush
    Thread.new do
      begin
        loop do
          hdr = io.read(2)
          break unless hdr && hdr.bytesize == 2
          b0 = hdr.getbyte(0)
          b1 = hdr.getbyte(1)
          opcode = b0 & 0x0f
          masked = (b1 & 0x80) != 0
          plen = b1 & 0x7f
          if plen == 126
            ext = io.read(2)
            break unless ext && ext.bytesize == 2
            plen = ext.unpack1("n")
          elsif plen == 127
            ext = io.read(8)
            break unless ext && ext.bytesize == 8
            plen = ext.unpack1("Q>")
          end
          mask = masked ? io.read(4) : nil
          payload = plen > 0 ? io.read(plen) : +""
          break if plen > 0 && (!payload || payload.bytesize != plen)
          if masked && mask
            m = mask.bytes
            out = payload.bytes.each_with_index.map { |b, idx| b ^ m[idx & 3] }.pack("C*")
            payload = out
          end
          break if opcode == 8
          resp_hdr = [0x80 | opcode, payload.bytesize].pack("CC")
          io.write(resp_hdr)
          io.write(payload)
          io.flush
        end
      rescue StandardError
      ensure
        io.close rescue nil
      end
    end
    head :switching_protocols
  end
end

BenchApp.initialize!
run BenchApp
