#![forbid(unsafe_code)]

/// Result of fitting Gunther's Universal Scalability Law and Amdahl's Law.
#[derive(Debug, Clone, PartialEq)]
pub struct UslFit {
    pub alpha: f64,
    pub beta: f64,
    pub n_max: Option<f64>,
    pub c_max: Option<f64>,
    pub amdahl_alpha: f64,
    pub r_squared: f64,
    pub rmse: f64,
}

/// Evaluate Gunther's USL capacity C(N) = N / (1 + alpha*(N-1) + beta*N*(N-1)).
pub fn predict_usl(n: f64, alpha: f64, beta: f64) -> f64 {
    if n <= 0.0 {
        return 0.0;
    }
    let denom = 1.0 + alpha * (n - 1.0) + beta * n * (n - 1.0);
    if denom <= 0.0 {
        return 0.0;
    }
    n / denom
}

fn compute_sse(points: &[(f64, f64)], alpha: f64, beta: f64) -> f64 {
    let mut sse = 0.0;
    for &(n, c) in points {
        let pred = predict_usl(n, alpha, beta);
        let diff = c - pred;
        sse += diff * diff;
    }
    sse
}

/// Fit Gunther's USL and Amdahl's Law from (N, C) pairs using deterministic NNLS.
pub fn fit_usl(raw_points: &[(f64, f64)], normalize: bool) -> Result<UslFit, String> {
    if raw_points.len() < 2 {
        return Err("At least 2 (N, C) observations are required".to_string());
    }
    for &(n, c) in raw_points {
        if !n.is_finite() || !c.is_finite() || n < 1.0 || c <= 0.0 {
            return Err("All observations must have finite N >= 1 and C > 0".to_string());
        }
    }

    let mut base_c = 1.0;
    if normalize {
        for &(n, c) in raw_points {
            if (n - 1.0).abs() <= 1e-9 {
                base_c = c;
                break;
            }
        }
    }

    let points: Vec<(f64, f64)> = raw_points
        .iter()
        .map(|&(n, c)| (n, c / base_c))
        .collect();

    let mut s11 = 0.0;
    let mut s12 = 0.0;
    let mut s22 = 0.0;
    let mut sy1 = 0.0;
    let mut sy2 = 0.0;

    for &(n, c) in &points {
        let x1 = n - 1.0;
        let x2 = n * (n - 1.0);
        let y = (n / c) - 1.0;
        s11 += x1 * x1;
        s12 += x1 * x2;
        s22 += x2 * x2;
        sy1 += x1 * y;
        sy2 += x2 * y;
    }

    let amdahl_alpha = if s11 > 1e-12 {
        (sy1 / s11).max(0.0)
    } else {
        0.0
    };

    let det = s11 * s22 - s12 * s12;
    let (mut alpha, mut beta) = if det.abs() > 1e-12 {
        (
            (s22 * sy1 - s12 * sy2) / det,
            (s11 * sy2 - s12 * sy1) / det,
        )
    } else {
        (amdahl_alpha, 0.0)
    };

    if alpha < 0.0 || beta < 0.0 {
        let a_only = if s11 > 1e-12 { (sy1 / s11).max(0.0) } else { 0.0 };
        let b_only = if s22 > 1e-12 { (sy2 / s22).max(0.0) } else { 0.0 };
        if alpha < 0.0 && beta < 0.0 {
            let sse_a = compute_sse(&points, a_only, 0.0);
            let sse_b = compute_sse(&points, 0.0, b_only);
            if sse_a <= sse_b {
                alpha = a_only;
                beta = 0.0;
            } else {
                alpha = 0.0;
                beta = b_only;
            }
        } else if alpha < 0.0 {
            alpha = 0.0;
            beta = b_only;
        } else {
            alpha = a_only;
            beta = 0.0;
        }
    }

    let (n_max, c_max) = if beta > 1e-12 {
        if alpha >= 1.0 {
            (Some(1.0), Some(predict_usl(1.0, alpha, beta)))
        } else {
            let nm = ((1.0 - alpha) / beta).sqrt();
            (Some(nm), Some(predict_usl(nm, alpha, beta)))
        }
    } else {
        (None, None)
    };

    let n_pts = points.len() as f64;
    let mean_c = points.iter().map(|&(_, c)| c).sum::<f64>() / n_pts;
    let mut sse = 0.0;
    let mut sst = 0.0;
    for &(n, c) in &points {
        let pred = predict_usl(n, alpha, beta);
        let err = c - pred;
        sse += err * err;
        let dev = c - mean_c;
        sst += dev * dev;
    }
    let rmse = (sse / n_pts).sqrt();
    let r_squared = if sst > 1e-12 {
        1.0 - (sse / sst)
    } else if sse <= 1e-12 {
        1.0
    } else {
        0.0
    };

    Ok(UslFit {
        alpha,
        beta,
        n_max,
        c_max,
        amdahl_alpha,
        r_squared,
        rmse,
    })
}

/// Encode bytes as lowercase hex string.
pub fn hex_encode(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for &b in bytes {
        out.push(HEX[(b >> 4) as usize] as char);
        out.push(HEX[(b & 0x0f) as usize] as char);
    }
    out
}

/// Decode a hex string into bytes.
pub fn hex_decode(hex: &str) -> Result<Vec<u8>, String> {
    let trimmed = hex.trim();
    if trimmed.len() % 2 != 0 {
        return Err("Odd-length hex payload".to_string());
    }
    let bytes = trimmed.as_bytes();
    let mut out = Vec::with_capacity(bytes.len() / 2);
    for chunk in bytes.chunks_exact(2) {
        let hi = hex_nibble(chunk[0])?;
        let lo = hex_nibble(chunk[1])?;
        out.push((hi << 4) | lo);
    }
    Ok(out)
}

fn hex_nibble(b: u8) -> Result<u8, String> {
    match b {
        b'0'..=b'9' => Ok(b - b'0'),
        b'a'..=b'f' => Ok(b - b'a' + 10),
        b'A'..=b'F' => Ok(b - b'A' + 10),
        _ => Err("Invalid hex character".to_string()),
    }
}

/// Process a single decoded command payload and return a response payload.
pub fn handle_command(payload: &str) -> String {
    let trimmed = payload.trim();
    if trimmed == "PING" {
        return "PONG".to_string();
    }
    let parts: Vec<&str> = trimmed.split('|').collect();
    if parts.len() != 3 || parts[0] != "USL" {
        return "ERR|Malformed command".to_string();
    }
    let normalize = match parts[1] {
        "1" => true,
        "0" => false,
        _ => return "ERR|Invalid normalize flag".to_string(),
    };
    let mut points = Vec::new();
    for pair in parts[2].split(',') {
        if pair.is_empty() {
            continue;
        }
        let kv: Vec<&str> = pair.split(':').collect();
        if kv.len() != 2 {
            return "ERR|Invalid point pair".to_string();
        }
        let n: f64 = match kv[0].parse() {
            Ok(v) => v,
            Err(_) => return "ERR|Invalid N value".to_string(),
        };
        let c: f64 = match kv[1].parse() {
            Ok(v) => v,
            Err(_) => return "ERR|Invalid C value".to_string(),
        };
        points.push((n, c));
    }
    match fit_usl(&points, normalize) {
        Ok(fit) => {
            let nm = fit
                .n_max
                .map(|v| format!("{v:.15}"))
                .unwrap_or_else(|| "NONE".to_string());
            let cm = fit
                .c_max
                .map(|v| format!("{v:.15}"))
                .unwrap_or_else(|| "NONE".to_string());
            format!(
                "OK|{:.15}|{:.15}|{}|{}|{:.15}|{:.15}|{:.15}",
                fit.alpha, fit.beta, nm, cm, fit.amdahl_alpha, fit.r_squared, fit.rmse
            )
        }
        Err(msg) => format!("ERR|{msg}"),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_exact_usl_recovery() {
        let alpha = 0.04;
        let beta = 0.005;
        let pts: Vec<(f64, f64)> = [1.0, 2.0, 4.0, 8.0, 16.0, 32.0]
            .iter()
            .map(|&n| (n, predict_usl(n, alpha, beta)))
            .collect();
        let fit = fit_usl(&pts, true).expect("fit should succeed");
        assert!((fit.alpha - alpha).abs() < 1e-9);
        assert!((fit.beta - beta).abs() < 1e-9);
        let expected_nmax = ((1.0 - alpha) / beta).sqrt();
        assert!((fit.n_max.unwrap() - expected_nmax).abs() < 1e-7);
        assert!(fit.r_squared > 0.999999);
    }

    #[test]
    fn test_amdahl_pure_no_beta() {
        let alpha = 0.1;
        let pts: Vec<(f64, f64)> = [1.0, 2.0, 4.0, 8.0, 16.0]
            .iter()
            .map(|&n| (n, predict_usl(n, alpha, 0.0)))
            .collect();
        let fit = fit_usl(&pts, true).expect("fit should succeed");
        assert!((fit.alpha - alpha).abs() < 1e-9);
        assert!(fit.beta < 1e-12);
        assert!(fit.n_max.is_none());
    }

    #[test]
    fn test_hex_roundtrip_and_command() {
        let cmd = "USL|1|1:1.0,2:1.9,4:3.4,8:5.2";
        let hex = hex_encode(cmd.as_bytes());
        let decoded = String::from_utf8(hex_decode(&hex).unwrap()).unwrap();
        assert_eq!(decoded, cmd);
        let resp = handle_command(&decoded);
        assert!(resp.starts_with("OK|"));
        assert_eq!(handle_command("PING"), "PONG");
    }
}
