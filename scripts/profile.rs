//! Run from the repository root. Set PROFILE_FIXTURES to replay API responses offline.
use base64::{engine::general_purpose::STANDARD, Engine};
use chrono::{Datelike, NaiveDate};
use serde_json::Value;
use std::{collections::HashMap, env, fmt::Write, fs, process::Command};
type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
type Fields = HashMap<String, String>;
const OWNER: &str = "Badmunda05";
const GH: &str = "https://api.github.com/";
fn load(url: &str, key: &str) -> Result<Vec<u8>> {
    if let Some(dir) = env::var_os("PROFILE_FIXTURES") {
        return Ok(fs::read(std::path::PathBuf::from(dir).join(key))?);
    }
    let mut cmd = Command::new("curl");
    cmd.args([
        "-q",
        "-fsS",
        "--retry",
        "2",
        "--max-time",
        "35",
        "-A",
        "Badmunda05-profile",
    ]);
    if url.starts_with(GH) {
        if let Ok(token) = env::var("GH_TOKEN") {
            cmd.arg("-H").arg(format!("Authorization: Bearer {token}"));
        }
    }
    let res = cmd.arg(url).output()?;
    if !res.status.success() {
        return Err(format!(
            "Failed to load {key}: {}",
            String::from_utf8_lossy(&res.stderr)
        )
        .into());
    }
    Ok(res.stdout)
}
fn json(url: &str, key: &str) -> Result<Value> {
    Ok(serde_json::from_slice(&load(url, key)?)?)
}
fn card(name: &str) -> Result<Value> {
    let data = json(
        &format!(
            "https://github-stats-eosin-one.vercel.app/api/{name}?username={OWNER}&format=json"
        ),
        &format!("{name}.json"),
    )?;
    if data["login"] != OWNER {
        return Err("Unexpected account".into());
    }
    Ok(data)
}
fn num(data: &Value, k: &str) -> Result<u64> {
    data[k]
        .as_u64()
        .ok_or_else(|| format!("Invalid {k}").into())
}
fn watchers(count: u64) -> Result<u64> {
    let mut sum = 0;
    let mut seen = 0;
    for page in 1..=count.div_ceil(100).max(1) {
        let key = if page == 1 {
            "repos".to_owned()
        } else {
            format!("repos-{page}")
        };
        let repos = json(
            &format!("{GH}users/{OWNER}/repos?per_page=100&type=owner&page={page}"),
            &key,
        )?;
        for p in repos.as_array().ok_or("Missing repositories")? {
            let name = p["name"].as_str().ok_or("Missing name")?;
            let repo = json(&format!("{GH}repos/{OWNER}/{name}"), &format!("gh-{name}"))?;
            sum += num(&repo, "subscribers_count")?;
            seen += 1;
        }
    }
    if seen != count {
        return Err("Incomplete repository list".into());
    }
    Ok(sum)
}
fn comma(v: u64) -> String {
    let s = v.to_string();
    let mut out = String::new();
    for (i, c) in s.chars().enumerate() {
        if i > 0 && (s.len() - i).is_multiple_of(3) {
            out.push(',')
        }
        out.push(c)
    }
    out
}
fn escape(s: &str) -> String {
    s.replace('&', "&amp;")
        .replace('<', "&lt;")
        .replace('>', "&gt;")
}
fn render(mut tpl: &str, f: &Fields) -> Result<String> {
    let mut out = String::new();
    while let Some((before, rest)) = tpl.split_once("{{") {
        let (key, after) = rest.split_once("}}").ok_or("Bad template")?;
        out.push_str(before);
        out.push_str(f.get(key).ok_or_else(|| format!("Missing {key}"))?);
        tpl = after;
    }
    out.push_str(tpl);
    Ok(out)
}
fn languages(data: &Value, f: &mut Fields) -> Result<()> {
    if data["bytes"] != true {
        return Err("Missing language byte counts".into());
    }
    let mut rows: Vec<(String, u64)> = serde_json::from_value(data["languages"].clone())?;
    let total = rows.iter().map(|r| r.1).sum::<u64>() as f64;
    if total == 0. {
        return Err("Empty language data".into());
    }
    if rows.len() > 6 {
        let other = rows.drain(5..).map(|r| r.1).sum();
        rows.push(("Other".into(), other))
    }
    f.insert("top".into(), escape(&rows[0].0));
    f.insert(
        "percent".into(),
        format!("{:.1}%", rows[0].1 as f64 / total * 100.),
    );
    let mut svg = String::new();
    let mut offset = 0.0;
    for (i, (name, n)) in rows.iter().enumerate() {
        let c = [
            "#c6a2ff", "#6feaff", "#ff94cf", "#50e8b0", "#ffd487", "#937cff",
        ][i];
        let y = 113 + i * 46;
        let pct = *n as f64 / total * 100.;
        writeln!(
            svg,
            r##"<circle cx="176" cy="222" r="112" fill="none" stroke="{c}" stroke-width="24" pathLength="100" stroke-dasharray="{:.3} 100" stroke-dashoffset="{offset:.3}" transform="rotate(-90 176 222)"/>
<circle cx="352" cy="{}" r="6" fill="{c}"/>
<text x="371" y="{y}" fill="#faf6ff" font-size="21" font-weight="600" text-anchor="start">{}</text>
<rect x="482" y="{}" width="177" height="13" rx="6" fill="#3b3355"/>
<rect x="482" y="{}" width="{:.4}" height="13" rx="6" fill="{c}"/>
<text x="762" y="{y}" fill="{c}" font-size="21" font-weight="600" text-anchor="end">{pct:.1}%</text>"##,
            (pct - 0.28).max(0.),
            y - 7,
            escape(name),
            y - 17,
            y - 17,
            (1.77 * pct).max(3.)
        )?;
        offset -= pct;
    }
    f.insert("languages".into(), svg);
    Ok(())
}
fn activity(data: &Value, f: &mut Fields) -> Result<()> {
    let days = data["days"].as_array().ok_or("Missing days")?;
    if !(7..=366).contains(&days.len()) {
        return Err("Invalid calendar length".into());
    }
    let start: NaiveDate = days[0]["date"].as_str().ok_or("Missing date")?.parse()?;
    let offset = start.weekday().num_days_from_sunday() as usize;
    let mut weeks = vec![0u64; (days.len() + offset).div_ceil(7)];
    let mut calendar = String::new();
    let mut recent = 0;
    for (i, d) in days.iter().enumerate() {
        let pos = i + offset;
        let count = num(d, "count")?;
        weeks[pos / 7] += count;
        if i >= days.len() - 7 {
            recent += count
        }
        let color = ["#362b50", "#5c3a93", "#9752da", "#c27aff", "#ffacdf"]
            .get(num(d, "level")? as usize)
            .ok_or("Invalid level")?;
        writeln!(
            calendar,
            r#"<rect x="{:.2}" y="{}" width="11.3" height="12" rx="2.5" fill="{color}"/>"#,
            34. + (pos / 7) as f64 * 13.85,
            615 + pos % 7 * 15
        )?;
    }
    let peak = weeks.iter().copied().max().unwrap_or(0).max(1) as f64;
    let mut line = String::new();
    for (i, v) in weeks.iter().enumerate() {
        write!(
            line,
            "{}{:.1} {:.1}",
            if i == 0 { "M" } else { " L" },
            34. + i as f64 * 731. / (weeks.len() - 1).max(1) as f64,
            593. - *v as f64 * 74. / peak
        )?;
    }
    let end: NaiveDate = data["through"]
        .as_str()
        .ok_or("Missing end date")?
        .parse()?;
    f.insert("line".into(), line);
    f.insert("calendar".into(), calendar);
    f.insert("dates".into(), format!("{start}   —   {end}"));
    f.insert("week".into(), recent.to_string());
    f.insert("current".into(), num(data, "current")?.to_string());
    f.insert("longest".into(), format!("{} days", num(data, "longest")?));
    f.insert(
        "active".into(),
        format!("{} active days", num(data, "active")?),
    );
    f.insert(
        "total".into(),
        format!("{} contributions", comma(num(data, "total")?)),
    );
    Ok(())
}
fn main() -> Result<()> {
    let stats = card("stats")?;
    let mut f = Fields::new();
    languages(&card("langstack")?, &mut f)?;
    activity(&card("streak")?, &mut f)?;
    let bytes = load(
        &format!(
            "https://avatars.githubusercontent.com/u/{}?s=200",
            num(&stats, "id")?
        ),
        "avatar",
    )?;
    let mime = if bytes.starts_with(b"\xff\xd8") {
        "jpeg"
    } else if bytes.starts_with(b"\x89PNG") {
        "png"
    } else {
        return Err("Invalid avatar".into());
    };
    f.insert(
        "avatar".into(),
        format!("data:image/{mime};base64,{}", STANDARD.encode(bytes)),
    );
    f.insert(
        "watchers".into(),
        comma(watchers(num(&stats, "publicRepos")?)?),
    );
    for (key, goal) in [
        ("stars", 100),
        ("commits", 2000),
        ("forks", 200),
        ("followers", 25),
        ("publicRepos", 20),
        ("prs", 10),
        ("issues", 0),
        ("following", 0),
        ("reviews", 0),
        ("gists", 0),
        ("originals", 0),
    ] {
        let v = stats[key].as_u64();
        f.insert(key.into(), v.map(comma).unwrap_or_else(|| "—".into()));
        if goal > 0 {
            f.insert(
                format!("{key}Width"),
                (v.unwrap_or(0).min(goal) as f64 / goal as f64 * 160.).to_string(),
            );
        }
    }
    let overview = render(include_str!("templates/overview.svg"), &f)?;
    let charts = render(include_str!("templates/activity.svg"), &f)?;
    fs::write("assets/overview.svg", overview)?;
    fs::write("assets/activity.svg", charts)?;
    Ok(())
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn format_counts() {
        assert_eq!(comma(0), "0");
        assert_eq!(comma(1234567), "1,234,567")
    }
    #[test]
    fn template_values_are_literal() {
        let mut f = Fields::new();
        f.insert("key".into(), escape("<&>{{x}}"));
        assert_eq!(render("{{key}}", &f).unwrap(), "&lt;&amp;&gt;{{x}}");
        assert!(render("{{missing}}", &f).is_err())
    }
    #[test]
    fn empty_languages_fail() {
        assert!(languages(
            &serde_json::json!({"bytes":true,"languages":[]}),
            &mut Fields::new()
        )
        .is_err())
    }
}
