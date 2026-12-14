use actix_files::Files;
use actix_web::{get, web, App, HttpRequest, HttpResponse, HttpServer, Responder};
use actix_ws::Message;
use futures_util::{stream, StreamExt};
use std::collections::HashMap;
use std::env;

#[get("/health")]
async fn health() -> impl Responder {
    HttpResponse::Ok()
        .content_type("application/json; charset=utf-8")
        .body(r#"{"status":"ok","server":"actix"}"#)
}

#[get("/api/json")]
async fn api_json() -> impl Responder {
    HttpResponse::Ok()
        .content_type("application/json; charset=utf-8")
        .body(r#"{"message":"Hello from actix","framework":"actix","zeroCopy":true}"#)
}

#[get("/api/users/{id}")]
async fn api_user(
    path: web::Path<String>,
    query: web::Query<HashMap<String, String>>,
) -> impl Responder {
    let id = path.into_inner();
    let fmt = query.get("format").map(|s| s.as_str()).unwrap_or("full");
    let body = format!(
        r#"{{"id":"{}","name":"user-{}","format":"{}","ok":true}}"#,
        id, id, fmt
    );
    HttpResponse::Ok()
        .content_type("application/json; charset=utf-8")
        .body(body)
}

#[get("/events")]
async fn sse_events(query: web::Query<HashMap<String, String>>) -> impl Responder {
    let count: usize = query
        .get("count")
        .and_then(|s| s.parse().ok())
        .filter(|&n| n > 0 && n <= 10000)
        .unwrap_or(10);
    let s = stream::iter((1..=count).map(|i| {
        let chunk = format!(
            "id: {}\nevent: tick\ndata: {{\"seq\":{},\"topic\":\"tick\"}}\n\n",
            i, i
        );
        Ok::<web::Bytes, actix_web::Error>(web::Bytes::from(chunk))
    }));
    HttpResponse::Ok()
        .insert_header(("Content-Type", "text/event-stream"))
        .insert_header(("Cache-Control", "no-cache"))
        .streaming(s)
}

#[get("/ws")]
async fn ws_echo(req: HttpRequest, stream: web::Payload) -> Result<HttpResponse, actix_web::Error> {
    let (res, mut session, mut msg_stream) = actix_ws::handle(&req, stream)?;
    actix_web::rt::spawn(async move {
        while let Some(Ok(msg)) = msg_stream.next().await {
            match msg {
                Message::Text(text) => {
                    if session.text(text).await.is_err() {
                        break;
                    }
                }
                Message::Binary(bin) => {
                    if session.binary(bin).await.is_err() {
                        break;
                    }
                }
                Message::Ping(bytes) => {
                    if session.pong(&bytes).await.is_err() {
                        break;
                    }
                }
                Message::Close(_) => break,
                _ => {}
            }
        }
        let _ = session.close(None).await;
    });
    Ok(res)
}

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    let port: u16 = env::var("BENCH_PORT")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(18083);
    let workers: usize = env::var("BENCH_WORKERS")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(4);
    let static_dir = env::var("BENCH_STATIC_DIR").unwrap_or_else(|_| ".".to_string());

    HttpServer::new(move || {
        App::new()
            .service(health)
            .service(api_json)
            .service(api_user)
            .service(sse_events)
            .service(ws_echo)
            .service(Files::new("/static", &static_dir))
    })
    .workers(workers)
    .bind(("127.0.0.1", port))?
    .run()
    .await
}
