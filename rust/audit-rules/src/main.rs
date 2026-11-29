//! CLI for the parity and benchmark harness: JSON lines in, JSON lines out.
//!   audit-rules            reads {"text": "..."} lines on stdin, writes {"score": n, "hits": [...]} lines (or {"error": "..."})
//!   audit-rules --bench N  same input; scores it N times single-threaded and N times on all cores, prints timings as JSON
use audit_rules::Rules;
use std::io::{self, BufRead, Write};
use std::time::Instant;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let bench = args
        .iter()
        .position(|a| a == "--bench")
        .and_then(|i| args.get(i + 1))
        .and_then(|n| n.parse::<usize>().ok());
    let mut texts: Vec<String> = Vec::new();
    let mut errors: Vec<Option<String>> = Vec::new();
    for line in io::stdin().lock().lines() {
        let line = line.expect("stdin");
        match serde_json::from_str::<serde_json::Value>(&line) {
            Ok(v) => match v.get("text").and_then(|t| t.as_str()) {
                Some(t) => {
                    texts.push(t.to_string());
                    errors.push(None);
                }
                None => {
                    texts.push(String::new());
                    errors.push(Some("no text field".into()));
                }
            },
            Err(e) => {
                texts.push(String::new());
                errors.push(Some(e.to_string()));
            }
        }
    }
    let rules = Rules::new();
    if let Some(n) = bench {
        let mut single = f64::INFINITY;
        let mut multi = f64::INFINITY;
        for _ in 0..n {
            let t0 = Instant::now();
            let s: usize = texts.iter().map(|t| rules.score_text(t).score).sum();
            single = single.min(t0.elapsed().as_secs_f64());
            std::hint::black_box(s);
            let t0 = Instant::now();
            let s: usize = rules.score_texts(&texts).iter().map(|r| r.score).sum();
            multi = multi.min(t0.elapsed().as_secs_f64());
            std::hint::black_box(s);
        }
        println!(
            "{}",
            serde_json::json!({"texts": texts.len(), "passes": n, "single_thread_s": single, "all_cores_s": multi,
                               "single_thread_texts_per_s": texts.len() as f64 / single, "all_cores_texts_per_s": texts.len() as f64 / multi,
                               "threads": std::thread::available_parallelism().map(|n| n.get()).unwrap_or(1)})
        );
        return;
    }
    let scores = rules.score_texts(&texts);
    let out = io::stdout();
    let mut out = out.lock();
    for (s, e) in scores.iter().zip(errors.iter()) {
        match e {
            Some(msg) => writeln!(out, "{}", serde_json::json!({"error": msg})).unwrap(),
            None => writeln!(out, "{}", serde_json::to_string(s).unwrap()).unwrap(),
        }
    }
}
