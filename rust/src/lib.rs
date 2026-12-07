#![forbid(unsafe_code)]

use std::collections::BTreeMap;

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\x08' => out.push_str("\\b"),
                '\x0c' => out.push_str("\\f"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    pub fn parse_json(input: &str) -> Result<JsonValue, String> {
        let mut parser = Parser {
            bytes: input.as_bytes(),
            pos: 0,
        };
        let val = parser.parse_value()?;
        parser.skip_ws();
        if parser.pos != parser.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                _ => Err("Unexpected token in JSON".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid bool".to_string())
            }
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else if matches!(b, b'.' | b'e' | b'E') {
                    is_float = true;
                    self.pos += 1;
                } else if matches!(b, b'+' | b'-') && self.pos > start {
                    let prev = self.bytes[self.pos - 1];
                    if matches!(prev, b'e' | b'E') {
                        self.pos += 1;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
            if !is_float {
                if let Ok(i) = s.parse::<i64>() {
                    return Ok(JsonValue::Int(i));
                }
            }
            let n: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
            if !n.is_finite() {
                return Err(format!("Non-finite number: {s}"));
            }
            Ok(JsonValue::Float(n))
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            if self.pos + 4 > self.bytes.len() {
                return Err("Invalid \\u escape".to_string());
            }
            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                .map_err(|e| e.to_string())?;
            let code = u16::from_str_radix(hex, 16).map_err(|e| e.to_string())?;
            self.pos += 4;
            Ok(code)
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.peek() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                self.pos += 1;
                if b == b'"' {
                    return Ok(out);
                }
                if b == b'\\' {
                    if self.pos >= self.bytes.len() {
                        return Err("Unterminated escape".to_string());
                    }
                    let esc = self.bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\x08'),
                        b'f' => out.push('\x0c'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let code = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.bytes[self.pos..].starts_with(b"\\u") {
                                    self.pos += 2;
                                    let low = self.read_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&low) {
                                        return Err("Invalid UTF-16 surrogate pair".to_string());
                                    }
                                    let combined = 0x10000
                                        + (((code as u32 - 0xD800) << 10)
                                            | (low as u32 - 0xDC00));
                                    let ch = char::from_u32(combined)
                                        .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                    out.push(ch);
                                } else {
                                    return Err("Unpaired high surrogate".to_string());
                                }
                            } else {
                                let ch = char::from_u32(code as u32)
                                    .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Unsupported escape".to_string()),
                    }
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && self.bytes[self.pos] >= 0x80 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|e| e.to_string())?;
                    out.push_str(slice);
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']'".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.peek() != Some(b':') {
                    return Err("Expected ':'".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}'".to_string()),
                }
            }
        }
    }
}

fn round4(v: f64) -> f64 {
    (v * 10000.0).round() / 10000.0
}

pub mod stigmergy_deadlock {
    use std::collections::BTreeMap;

    use super::round4;
    use crate::json::JsonValue;

    pub fn handle_detect_stigmergy_deadlocks(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let workers = payload
            .get("workers")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing 'workers' array".to_string())?;

        let global_now = payload.get("now_ts").and_then(|v| v.as_f64());
        let global_thresh = payload
            .get("stall_threshold_sec")
            .and_then(|v| v.as_f64())
            .unwrap_or(60.0)
            .max(1.0);

        let mut zombie_workers: Vec<JsonValue> = Vec::new();
        let mut results: Vec<JsonValue> = Vec::with_capacity(workers.len());
        let mut healthy_count: i64 = 0;
        let mut stopped_count: i64 = 0;
        let mut zombie_count: i64 = 0;

        for (idx, item) in workers.iter().enumerate() {
            let obj = item
                .as_object()
                .ok_or_else(|| format!("Worker at index {idx} must be an object"))?;
            let worker_id = obj
                .get("worker_id")
                .and_then(|v| v.as_str())
                .map(|s| s.trim().to_string())
                .filter(|s| !s.is_empty())
                .unwrap_or_else(|| format!("worker-{idx}"));
            let pid_alive = obj.get("pid_alive").and_then(|v| v.as_bool()).unwrap_or(true);
            let last_mtime = obj.get("last_mtime").and_then(|v| v.as_f64()).unwrap_or(0.0);
            let prev_mtime = obj.get("prev_mtime").and_then(|v| v.as_f64()).unwrap_or(last_mtime);
            let now_ts = obj
                .get("now_ts")
                .and_then(|v| v.as_f64())
                .or(global_now)
                .unwrap_or(last_mtime);
            let thresh = obj
                .get("stall_threshold_sec")
                .and_then(|v| v.as_f64())
                .unwrap_or(global_thresh)
                .max(1.0);
            let bytes_delta = obj.get("bytes_written_delta").and_then(|v| v.as_f64()).unwrap_or(0.0);

            let elapsed = (now_ts - last_mtime).max(0.0);
            let mtime_delta = last_mtime - prev_mtime;
            let no_progress = mtime_delta <= 0.0 && bytes_delta <= 0.0;

            let state = if pid_alive && (elapsed > thresh || (no_progress && elapsed > thresh * 0.5)) {
                zombie_count += 1;
                zombie_workers.push(JsonValue::Str(worker_id.clone()));
                "zombie_deadlock"
            } else if !pid_alive && elapsed > thresh {
                stopped_count += 1;
                "stopped"
            } else {
                healthy_count += 1;
                "healthy"
            };

            let velocity = if bytes_delta > 0.0 {
                round4(bytes_delta / elapsed.max(1.0))
            } else if mtime_delta > 0.0 {
                round4(1.0 / elapsed.max(1.0))
            } else {
                0.0
            };

            let mut entry = BTreeMap::new();
            entry.insert("worker_id".to_string(), JsonValue::Str(worker_id));
            entry.insert("state".to_string(), JsonValue::Str(state.to_string()));
            entry.insert("elapsed_sec".to_string(), JsonValue::Float(round4(elapsed)));
            entry.insert("velocity".to_string(), JsonValue::Float(velocity));
            results.push(JsonValue::Object(entry));
        }

        let status = if zombie_count > 0 {
            "deadlock_detected"
        } else {
            "healthy"
        };

        let mut res = BTreeMap::new();
        res.insert("total_workers".to_string(), JsonValue::Int(workers.len() as i64));
        res.insert("zombie_count".to_string(), JsonValue::Int(zombie_count));
        res.insert("healthy_count".to_string(), JsonValue::Int(healthy_count));
        res.insert("stopped_count".to_string(), JsonValue::Int(stopped_count));
        res.insert("zombie_workers".to_string(), JsonValue::Array(zombie_workers));
        res.insert("results".to_string(), JsonValue::Array(results));
        res.insert("status".to_string(), JsonValue::Str(status.to_string()));
        Ok(JsonValue::Object(res))
    }
}

pub mod apoptosis_sweeper {
    use std::collections::BTreeMap;

    use super::round4;
    use crate::json::JsonValue;

    pub fn handle_sweep_apoptosis_ttl(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let resources = payload
            .get("resources")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing 'resources' array".to_string())?;
        let now_ts = payload.get("now_ts").and_then(|v| v.as_f64()).unwrap_or(0.0);

        let mut expired_ids: Vec<JsonValue> = Vec::new();
        let mut active_count: i64 = 0;
        let mut pinned_count: i64 = 0;

        for (idx, item) in resources.iter().enumerate() {
            let obj = item
                .as_object()
                .ok_or_else(|| format!("Resource at index {idx} must be an object"))?;
            let rid = obj
                .get("resource_id")
                .and_then(|v| v.as_str())
                .map(|s| s.trim().to_string())
                .filter(|s| !s.is_empty())
                .unwrap_or_else(|| format!("res-{idx}"));
            let created_ts = obj.get("created_ts").and_then(|v| v.as_f64()).unwrap_or(0.0);
            let ttl = obj.get("ttl_seconds").and_then(|v| v.as_f64()).unwrap_or(0.0);
            let pinned = obj.get("pinned").and_then(|v| v.as_bool()).unwrap_or(false);

            if pinned {
                pinned_count += 1;
            }
            let age = (now_ts - created_ts).max(0.0);
            let is_expired = !pinned && ttl >= 0.0 && age > ttl;
            if is_expired {
                expired_ids.push(JsonValue::Str(rid));
            } else {
                active_count += 1;
            }
        }

        let total = resources.len();
        let expired_count = expired_ids.len();
        let ratio = if total == 0 {
            0.0
        } else {
            round4(expired_count as f64 / total as f64)
        };
        let status = if expired_count > 0 {
            "sweep_required"
        } else {
            "clean"
        };

        let mut res = BTreeMap::new();
        res.insert("total_resources".to_string(), JsonValue::Int(total as i64));
        res.insert("expired_count".to_string(), JsonValue::Int(expired_count as i64));
        res.insert("active_count".to_string(), JsonValue::Int(active_count));
        res.insert("pinned_count".to_string(), JsonValue::Int(pinned_count));
        res.insert("expired_ids".to_string(), JsonValue::Array(expired_ids));
        res.insert("apoptose_ratio".to_string(), JsonValue::Float(ratio));
        res.insert("status".to_string(), JsonValue::Str(status.to_string()));
        Ok(JsonValue::Object(res))
    }
}

pub mod luhmann_spikes {
    use std::collections::BTreeMap;

    use super::round4;
    use crate::json::JsonValue;

    pub fn handle_detect_luhmann_log_spikes(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let raw_rates = payload
            .get("rates")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing 'rates' array".to_string())?;
        let window = payload
            .get("window")
            .and_then(|v| v.as_i64())
            .unwrap_or(5)
            .max(1) as usize;
        let z_thresh = payload
            .get("z_threshold")
            .and_then(|v| v.as_f64())
            .unwrap_or(2.5)
            .max(0.1);

        let mut rates: Vec<f64> = Vec::with_capacity(raw_rates.len());
        for (idx, item) in raw_rates.iter().enumerate() {
            let val = item
                .as_f64()
                .ok_or_else(|| format!("Rate at index {idx} must be a number"))?;
            rates.push(val);
        }

        let mut spikes: Vec<JsonValue> = Vec::new();
        let mut max_z: f64 = 0.0;

        for i in 1..rates.len() {
            let start = i.saturating_sub(window);
            let slice = &rates[start..i];
            let n = slice.len() as f64;
            let mean = slice.iter().sum::<f64>() / n;
            let var = slice.iter().map(|&x| (x - mean) * (x - mean)).sum::<f64>() / n;
            let std = var.sqrt();
            let z = if std > 1e-9 {
                (rates[i] - mean) / std
            } else if rates[i] > mean * 2.0 && rates[i] > 0.0 {
                10.0
            } else {
                0.0
            };
            if z > max_z {
                max_z = z;
            }
            if z >= z_thresh {
                let mut sp = BTreeMap::new();
                sp.insert("index".to_string(), JsonValue::Int(i as i64));
                sp.insert("rate".to_string(), JsonValue::Float(round4(rates[i])));
                sp.insert("z_score".to_string(), JsonValue::Float(round4(z)));
                sp.insert("baseline_mean".to_string(), JsonValue::Float(round4(mean)));
                spikes.push(JsonValue::Object(sp));
            }
        }

        let spike_count = spikes.len();
        let status = if spike_count > 0 { "anomaly" } else { "nominal" };

        let mut res = BTreeMap::new();
        res.insert("sample_count".to_string(), JsonValue::Int(rates.len() as i64));
        res.insert("spike_count".to_string(), JsonValue::Int(spike_count as i64));
        res.insert("spikes".to_string(), JsonValue::Array(spikes));
        res.insert("max_z_score".to_string(), JsonValue::Float(round4(max_z)));
        res.insert("status".to_string(), JsonValue::Str(status.to_string()));
        Ok(JsonValue::Object(res))
    }
}

pub mod bash_negativa {
    use std::collections::BTreeMap;

    use crate::json::JsonValue;

    const CRITICAL_PATTERNS: &[(&str, &str)] = &[
        ("rm -rf /", "root_recursive_delete"),
        ("rm -rf /*", "root_wildcard_delete"),
        ("mkfs.", "filesystem_format"),
        ("dd if=", "raw_block_device_write"),
        (":(){:|:&};:", "fork_bomb"),
        ("> /dev/sd", "raw_disk_overwrite"),
        ("chmod -r 777 /", "root_permission_wipe"),
    ];

    const HIGH_PATTERNS: &[(&str, &str)] = &[
        ("rm -rf", "recursive_force_delete"),
        ("git push --force", "git_force_push"),
        ("git push -f", "git_force_push"),
        ("git reset --hard", "git_hard_reset"),
        ("drop table", "sql_drop_table"),
        ("drop database", "sql_drop_database"),
        ("truncate table", "sql_truncate_table"),
        ("kill -9 -1", "kill_all_processes"),
    ];

    const MEDIUM_PATTERNS: &[(&str, &str)] = &[
        ("rm -r", "recursive_delete"),
        ("git clean -fd", "git_clean_untracked"),
        ("chmod 777", "world_writable_chmod"),
        ("pkill -9", "force_process_kill"),
        ("docker system prune -a", "docker_prune_all"),
    ];

    pub fn handle_classify_bash_negativa(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let cmd = payload
            .get("command")
            .and_then(|v| v.as_str())
            .ok_or_else(|| "Missing 'command' string".to_string())?;
        let lower = cmd.to_lowercase();

        let mut matched: Vec<JsonValue> = Vec::new();
        let mut severity = "low";
        let mut score = 0.0_f64;
        let mut blocked = false;

        for &(pat, rule) in CRITICAL_PATTERNS {
            if lower.contains(pat) {
                matched.push(JsonValue::Str(rule.to_string()));
                severity = "critical";
                score = 1.0;
                blocked = true;
            }
        }
        if severity != "critical" {
            for &(pat, rule) in HIGH_PATTERNS {
                if lower.contains(pat) {
                    matched.push(JsonValue::Str(rule.to_string()));
                    severity = "high";
                    score = 0.8;
                    blocked = true;
                }
            }
        }
        if severity == "low" {
            for &(pat, rule) in MEDIUM_PATTERNS {
                if lower.contains(pat) {
                    matched.push(JsonValue::Str(rule.to_string()));
                    severity = "medium";
                    score = 0.45;
                }
            }
        }

        let recommendation = if blocked {
            "Block execution and require explicit dry-run or scoped target."
        } else if severity == "medium" {
            "Proceed with caution and verify target paths before execution."
        } else {
            "Command passes Via-Negativa safety gate."
        };

        let mut res = BTreeMap::new();
        res.insert("command".to_string(), JsonValue::Str(cmd.to_string()));
        res.insert("blocked".to_string(), JsonValue::Bool(blocked));
        res.insert("severity".to_string(), JsonValue::Str(severity.to_string()));
        res.insert("blast_radius_score".to_string(), JsonValue::Float(score));
        res.insert("matched_rules".to_string(), JsonValue::Array(matched));
        res.insert("recommendation".to_string(), JsonValue::Str(recommendation.to_string()));
        Ok(JsonValue::Object(res))
    }
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(true));
    map.insert("result".to_string(), result);
    JsonValue::Object(map)
}

pub fn err_response(msg: &str) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(false));
    map.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(map)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(obj) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = obj.get("op").and_then(|v| v.as_str()) else {
        return err_response("Missing string field 'op'");
    };
    let empty = BTreeMap::new();
    let payload = obj
        .get("payload")
        .and_then(|v| v.as_object())
        .unwrap_or(&empty);

    match op {
        "ping" => {
            let mut res = BTreeMap::new();
            res.insert(
                "worker".to_string(),
                JsonValue::Str("stigmergy-guard-worker".to_string()),
            );
            res.insert(
                "version".to_string(),
                JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()),
            );
            res.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            ok_response(JsonValue::Object(res))
        }
        "detect_stigmergy_deadlocks" => {
            match stigmergy_deadlock::handle_detect_stigmergy_deadlocks(payload) {
                Ok(val) => ok_response(val),
                Err(e) => err_response(&e),
            }
        }
        "sweep_apoptosis_ttl" => match apoptosis_sweeper::handle_sweep_apoptosis_ttl(payload) {
            Ok(val) => ok_response(val),
            Err(e) => err_response(&e),
        },
        "detect_luhmann_log_spikes" => {
            match luhmann_spikes::handle_detect_luhmann_log_spikes(payload) {
                Ok(val) => ok_response(val),
                Err(e) => err_response(&e),
            }
        }
        "classify_bash_negativa" => match bash_negativa::handle_classify_bash_negativa(payload) {
            Ok(val) => ok_response(val),
            Err(e) => err_response(&e),
        },
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_stigmergy_deadlock() {
        let req = json::parse_json(
            r#"{"op":"detect_stigmergy_deadlocks","payload":{"now_ts":200.0,"stall_threshold_sec":60.0,"workers":[{"worker_id":"w1","pid_alive":true,"last_mtime":100.0,"prev_mtime":100.0}]}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("zombie_count").and_then(|v| v.as_i64()), Some(1));
    }

    #[test]
    fn test_apoptosis_ttl() {
        let req = json::parse_json(
            r#"{"op":"sweep_apoptosis_ttl","payload":{"now_ts":500.0,"resources":[{"resource_id":"flag-1","created_ts":100.0,"ttl_seconds":300.0},{"resource_id":"flag-2","created_ts":450.0,"ttl_seconds":300.0}]}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("expired_count").and_then(|v| v.as_i64()), Some(1));
    }

    #[test]
    fn test_luhmann_spikes() {
        let req = json::parse_json(
            r#"{"op":"detect_luhmann_log_spikes","payload":{"rates":[10.0,11.0,9.5,10.5,10.0,50.0],"window":5,"z_threshold":2.5}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("spike_count").and_then(|v| v.as_i64()), Some(1));
    }

    #[test]
    fn test_bash_negativa() {
        let req = json::parse_json(
            r#"{"op":"classify_bash_negativa","payload":{"command":"rm -rf /"}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("blocked").and_then(|v| v.as_bool()), Some(true));
        assert_eq!(res.get("severity").and_then(|v| v.as_str()), Some("critical"));
    }
}
