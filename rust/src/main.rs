#![forbid(unsafe_code)]

use std::env;
use std::io::{self, BufRead, Write};

use amdahl_liebig_worker::{handle_command, hex_decode, hex_encode};

fn run_worker() -> io::Result<()> {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line_res in stdin.lock().lines() {
        let line = line_res?;
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let response = match hex_decode(trimmed) {
            Ok(bytes) => match String::from_utf8(bytes) {
                Ok(payload) => handle_command(&payload),
                Err(_) => "ERR|Invalid UTF-8 payload".to_string(),
            },
            Err(err) => format!("ERR|{err}"),
        };
        let encoded = hex_encode(response.as_bytes());
        writeln!(out, "{encoded}")?;
        out.flush()?;
    }
    Ok(())
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.iter().any(|a| a == "--worker") {
        if let Err(err) = run_worker() {
            eprintln!("worker error: {err}");
            std::process::exit(1);
        }
    } else {
        println!("amdahl-liebig-worker 1.0.0 (pass --worker for hex-framed stdio mode)");
    }
}
