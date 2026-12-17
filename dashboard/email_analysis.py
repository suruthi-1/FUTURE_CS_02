"""
dashboard.py - the Phishing Email Analysis dashboard in the Command Prompt AND in the browser.

Only Python is needed. There is nothing to install.

Run (Command Prompt, in the folder that contains this file):
    python dashboard.py          shows the dashboard in this window AND opens it in the browser
    python dashboard.py --cmd    Command Prompt version only
    python dashboard.py --web    browser version only

In the Command Prompt menu you can type:
    1-6  open an email's details      s  summary      a  action plan
    o    open the browser again       q  quit

The browser address is  http://127.0.0.1:8000
The script also saves  dashboard.html  (double-click it to open it in the browser).

All the content is in the DATA section below. Change it in Notepad, run the script
again, and both versions update.
"""

import json
import os
import sys
import textwrap
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 8000
PDF_FILE = "phishing_dashboard_carousel.pdf"   # optional: put the PDF in the same folder

# ------------------------------------------------------------------
# DATA (edit this part)
# ------------------------------------------------------------------
DATA = {
    "title": "Phishing Email Analysis Dashboard",
    "author": "Suruthi D",
    "date": "December 2026",
    "withHeaders": 3,        # emails that had usable headers
    "authFailed": 2,         # of those, how many failed SPF/DKIM/DMARC
    "emails": [
        {
            "id": "E1", "title": "Account lock warning (task example)",
            "risk": "Phishing", "illustrative": False, "headers": "Not available",
            "what": "A fake security alert saying your account will be locked in 24 hours unless you click Verify Now.",
            "evidence": "Unverifiable sender (Security Team), fear and a 24-hour deadline, look-alike link domain, generic greeting.",
            "why": "It pushes you to act fast on a fake login page where the password is stolen.",
            "todo": "Do not click. Go to the real website yourself and report the email.",
        },
        {
            "id": "E2", "title": "Fake fax notification",
            "risk": "Phishing", "illustrative": False, "headers": "Not available (redacted)",
            "what": "A notice that a new fax has arrived, with a Print & Preview link.",
            "evidence": "Gibberish sender name, SharePoint heading but MetroFax signature, the button goes to the attacker's domain while the footer links go to the real site, no real attachment.",
            "why": "The link leads to a fake login page that steals the password.",
            "todo": "Do not click. Report it. Real fax services do not mix brands.",
        },
        {
            "id": "E3", "title": "Spoofed voice message",
            "risk": "Phishing", "illustrative": False, "headers": "Failed",
            "what": "A fake voice message notice that looks like an internal company email and asks you to download an attachment.",
            "evidence": "SPF fail, DKIM none, DMARC fail. The date placeholder was never filled in and the two phone numbers do not match.",
            "why": "It copies the company's own address, so staff are more likely to trust it and open the attachment.",
            "todo": "Do not open it, report it to the security team, and enforce DMARC so spoofed mail is blocked.",
        },
        {
            "id": "E4", "title": "Fake OKX wallet extension",
            "risk": "Phishing", "illustrative": False, "headers": "Failed",
            "what": "A promotional email pushing a free OKX Web3 wallet extension for Chrome.",
            "evidence": "SPF none, DKIM fail, DMARC none. The sender is an unrelated company and the install link uses look-alike Cyrillic letters.",
            "why": "A fake wallet extension can steal a recovery phrase and empty a crypto wallet.",
            "todo": "Never install extensions from email links. Open the official store yourself and report the email.",
        },
        {
            "id": "E5", "title": "Credit consolidation offer",
            "risk": "Suspicious", "illustrative": False, "headers": "Passed",
            "what": "An unsolicited French-language offer to combine your loans at a very competitive rate.",
            "evidence": "SPF, DKIM and DMARC all passed, but a university account is sending a finance offer, the names do not match, and every link goes through a tracking domain with a hidden pixel.",
            "why": "Clicking confirms your address is active. It passes the technical checks but the content is not trustworthy.",
            "todo": "Do not click or use the unsubscribe links. Mark it as spam.",
        },
        {
            "id": "E6", "title": "Order shipped (illustrative example)",
            "risk": "Safe", "illustrative": True, "headers": "Not applicable",
            "what": "A written example of a normal shipping notification, made for comparison.",
            "evidence": "The sender matches the brand domain, it uses your name, and there is no urgency or request for a password.",
            "why": "It shows what a Safe email looks like next to the phishing ones.",
            "todo": "In real life, also check the headers and that links go to the official site.",
        },
    ],
    "signs": [
        {"label": "Sender or brand mismatch (E2, E3, E4, E5)", "count": 4, "of": 5},
        {"label": "Suspicious or look-alike links (E1, E2, E4, E5)", "count": 4, "of": 5},
        {"label": "Action bait: verify, open, install (E1, E2, E3, E4)", "count": 4, "of": 5},
        {"label": "Failed SPF, DKIM, DMARC (E3, E4)", "count": 2, "of": 3},
        {"label": "Fear or urgency language (E1)", "count": 1, "of": 5},
    ],
    "actions": [
        {"title": "This week", "color": "red", "items": [
            "Report suspicious emails to the security team",
            "Never open unexpected attachments or install extensions from email links",
            "Check urgent requests by calling a known number"]},
        {"title": "Within 30 days", "color": "amber", "items": [
            "Turn on multi-factor authentication",
            "Publish SPF, DKIM and DMARC records and enforce DMARC",
            "Run a short phishing awareness session"]},
        {"title": "When convenient", "color": "green", "items": [
            "Run regular phishing simulations",
            "Keep browsers and software updated",
            "Review email filtering rules"]},
    ],
    "lesson": "Passing SPF, DKIM and DMARC does not make an email safe. Email 5 passed all three and was still unwanted and tracked, so always check the content and links too.",
    "tools": "Google Messageheader, browser (links inspected by hovering only), Notepad, public sample repositories.",
    "files": ["email1.txt", "email2.txt", "email3.txt", "email4.txt", "email5.txt",
              "email6_illustrative.txt", "header_okx.png", "Phishing_Detection_Awareness_Report.pdf"],
}

# ------------------------------------------------------------------
# THE WEB PAGE (HTML + CSS + JavaScript)
# ------------------------------------------------------------------
PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Phishing Email Analysis Dashboard</title>
<style>
  :root { --bg:#f4f6fa; --ink:#1c2a3a; --navy:#1e3a5f; --gray:#5f6f82; --border:#e3e8ef;
          --track:#eef1f5; --red:#d32f2f; --amber:#f9a825; --green:#388e3c; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink);
         font-family:"Segoe UI", system-ui, Arial, sans-serif; }
  .wrap { max-width:1180px; margin:0 auto; padding:32px 20px 60px; }
  header { display:flex; flex-wrap:wrap; gap:14px; justify-content:space-between; align-items:flex-start; }
  h1 { margin:0; font-size:28px; color:var(--navy); }
  .sub { margin-top:6px; color:var(--gray); font-size:15px; }
  .badge { background:var(--red); color:#fff; font-weight:700; padding:12px 20px; border-radius:10px; font-size:15px; }
  .grid5 { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:16px; margin:22px 0 16px; }
  .grid2 { display:grid; grid-template-columns:5fr 7fr; gap:16px; }
  @media (max-width:860px) { .grid2 { grid-template-columns:1fr; } }
  .card { background:#fff; border:1px solid var(--border); border-radius:18px; padding:20px 24px; }
  .kpi .n { font-size:38px; font-weight:700; line-height:1.1; }
  .kpi .l { color:var(--gray); font-size:15px; margin-top:4px; }
  h2 { margin:0 0 14px; font-size:20px; color:var(--navy); }
  .donut-row { display:flex; align-items:center; gap:28px; flex-wrap:wrap; }
  .legend div { font-size:18px; margin:8px 0; }
  .sq { display:inline-block; width:14px; height:14px; margin-right:10px; vertical-align:-1px; }
  .bar { margin-bottom:14px; }
  .bar .top { display:flex; justify-content:space-between; font-size:16px; margin-bottom:6px; }
  .bar .top b { color:var(--navy); }
  .track { height:12px; background:var(--track); border-radius:6px; }
  .fill { height:12px; background:var(--navy); border-radius:6px; }
  .section { margin-top:16px; }
  .chips { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:16px; }
  .chip { border:1px solid #dfe5ec; background:#fff; color:var(--ink); border-radius:20px; padding:8px 18px;
          font-size:15px; cursor:pointer; font-family:inherit; }
  .chip.on { background:var(--navy); color:#fff; border-color:var(--navy); }
  details.email { background:#fff; border:1px solid var(--border); border-left:7px solid var(--red);
                  border-radius:12px; margin-bottom:10px; }
  details.email.amber { border-left-color:var(--amber); }
  details.email.green { border-left-color:var(--green); }
  details.email[hidden] { display:none; }
  details.email summary { display:flex; align-items:center; gap:16px; padding:14px 20px; cursor:pointer;
                          font-size:18px; font-weight:600; list-style:none; }
  details.email summary::-webkit-details-marker { display:none; }
  .eid { color:#6b7a8c; width:34px; }
  .etitle { flex:1; }
  .tag { color:#fff; font-size:13px; font-weight:700; padding:5px 14px; border-radius:14px; }
  .tag.red { background:var(--red); } .tag.green { background:var(--green); }
  .tag.amber { background:var(--amber); color:#2b2b2b; }
  .body { padding:0 20px 16px 70px; font-size:16px; line-height:1.55; color:#26364a; }
  .body p { margin:8px 0; } .body b { color:var(--navy); }
  .hint { color:var(--gray); font-size:14px; margin:-6px 0 14px; }
  .actions { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:16px; }
  .act { background:#fff; border:1px solid var(--border); border-top:6px solid var(--red); border-radius:18px; padding:18px 24px; }
  .act.amber { border-top-color:var(--amber); } .act.green { border-top-color:var(--green); }
  .act h3 { margin:0 0 8px; font-size:20px; }
  .act li { margin:6px 0; font-size:16px; line-height:1.45; }
  .lesson { background:#fff8e1; border:1px solid #f3dd9a; color:#5a4300; border-radius:14px; padding:16px 24px;
            font-size:17px; margin:16px 0; }
  .file { display:inline-block; font-family:Consolas, monospace; font-size:13px; background:var(--track);
          border-radius:6px; padding:3px 9px; margin:0 6px 8px 0; }
  .pdf { display:inline-block; margin-top:10px; color:var(--navy); font-weight:600; }
  footer { margin-top:30px; color:var(--gray); font-size:13px; }
</style>
</head>
<body>
<div class="wrap" id="app">Loading...</div>
<script>
window.EMBEDDED = __EMBEDDED__;
const COLOR = { Phishing: "red", Suspicious: "amber", Safe: "green" };

function esc(s) {
  return String(s).replace(/[&<>"']/g, function (m) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m];
  });
}

(window.EMBEDDED ? Promise.resolve(window.EMBEDDED) : fetch("/data.json").then(function (r) { return r.json(); }))
  .then(render)
  .catch(function () {
    document.getElementById("app").textContent =
      "Could not load the data. Make sure app.py is running and open http://127.0.0.1:8000";
  });

function render(d) {
  const analyzed = d.emails.filter(function (e) { return !e.illustrative; });
  const total = analyzed.length;
  const count = function (list, risk) { return list.filter(function (e) { return e.risk === risk; }).length; };
  const nP = count(analyzed, "Phishing"), nS = count(analyzed, "Suspicious"), nSafe = count(d.emails, "Safe");

  // donut chart
  const r = 66, C = 2 * Math.PI * r;
  const dP = C * nP / total, dS = C * nS / total;
  const donut =
    '<svg width="190" height="190" viewBox="0 0 190 190"><g transform="rotate(-90 95 95)">' +
    '<circle cx="95" cy="95" r="' + r + '" fill="none" stroke="#d32f2f" stroke-width="58" stroke-dasharray="' + dP + " " + C + '"/>' +
    '<circle cx="95" cy="95" r="' + r + '" fill="none" stroke="#f9a825" stroke-width="58" stroke-dasharray="' + dS + " " + C +
    '" stroke-dashoffset="' + (-dP) + '"/></g>' +
    '<text x="95" y="109" text-anchor="middle" font-size="42" font-weight="700" fill="#1c2a3a">' + total + "</text></svg>";

  const kpis = [
    [total, "#1c2a3a", "Emails analyzed"],
    [nP, "#d32f2f", "Phishing"],
    [nS, "#f9a825", "Suspicious"],
    [nSafe, "#388e3c", "Safe (illustrative example)"],
    [d.authFailed + " / " + d.withHeaders, "#1c2a3a", "With headers, failed authentication"],
  ].map(function (k) {
    return '<div class="card kpi"><div class="n" style="color:' + k[1] + '">' + esc(k[0]) +
           '</div><div class="l">' + esc(k[2]) + "</div></div>";
  }).join("");

  const bars = d.signs.map(function (s) {
    return '<div class="bar"><div class="top"><span>' + esc(s.label) + "</span><b>" + s.count + " / " + s.of +
           '</b></div><div class="track"><div class="fill" style="width:' + (100 * s.count / s.of) + '%"></div></div></div>';
  }).join("");

  const emails = d.emails.map(function (e) {
    const c = COLOR[e.risk];
    return '<details class="email ' + c + '" data-risk="' + esc(e.risk) + '"><summary><span class="eid">' + esc(e.id) +
      '</span><span class="etitle">' + esc(e.title) + '</span><span class="tag ' + c + '">' + esc(e.risk) + "</span></summary>" +
      '<div class="body"><p><b>What it is:</b> ' + esc(e.what) + "</p><p><b>Evidence:</b> " + esc(e.evidence) +
      "</p><p><b>Headers:</b> " + esc(e.headers) + "</p><p><b>Why it matters:</b> " + esc(e.why) +
      "</p><p><b>What to do:</b> " + esc(e.todo) + "</p></div></details>";
  }).join("");

  const filters = [["All", d.emails.length], ["Phishing", count(d.emails, "Phishing")],
                   ["Suspicious", count(d.emails, "Suspicious")], ["Safe", count(d.emails, "Safe")]]
    .map(function (f, i) {
      return '<button class="chip' + (i === 0 ? " on" : "") + '" data-filter="' + f[0] + '">' + f[0] + " (" + f[1] + ")</button>";
    }).join("");

  const actions = d.actions.map(function (a) {
    return '<div class="act ' + esc(a.color) + '"><h3>' + esc(a.title) + "</h3><ul>" +
      a.items.map(function (i) { return "<li>" + esc(i) + "</li>"; }).join("") + "</ul></div>";
  }).join("");

  const files = d.files.map(function (f) { return '<span class="file">' + esc(f) + "</span>"; }).join("");
  const pdf = d.pdf ? '<a class="pdf" href="' + esc(d.pdf) + '">Download the PDF version</a>' : "";

  document.getElementById("app").innerHTML =
    '<header><div><h1>' + esc(d.title) + '</h1><div class="sub">Passive, read-only (no links clicked) | ' + total +
    " analyzed + " + (d.emails.length - total) + " illustrative | " + esc(d.date) + " | Prepared by " + esc(d.author) +
    '</div></div><div class="badge">VERDICT: ' + nP + " OF " + total + " PHISHING</div></header>" +
    '<div class="grid5">' + kpis + "</div>" +
    '<div class="grid2"><div class="card"><h2>Findings by risk</h2><div class="donut-row">' + donut +
    '<div class="legend"><div><span class="sq" style="background:#d32f2f"></span>Phishing: ' + nP +
    '</div><div><span class="sq" style="background:#f9a825"></span>Suspicious: ' + nS + "</div></div></div></div>" +
    '<div class="card"><h2>Warning signs seen across the emails</h2>' + bars + "</div></div>" +
    '<div class="card section"><h2>Emails</h2><div class="chips">' + filters + '</div><p class="hint">Click an email to see the details.</p>' +
    emails + "</div>" +
    '<div class="section"><h2 style="margin-top:22px">Action plan</h2><div class="actions">' + actions + "</div></div>" +
    '<div class="lesson"><b>Key lesson:</b> ' + esc(d.lesson) + "</div>" +
    '<div class="card"><h2>Evidence and tools</h2><p>Tools: ' + esc(d.tools) + "</p><div>Evidence: " + files + "</div>" + pdf + "</div>" +
    "<footer>Press Ctrl+C in the Command Prompt window to stop the server.</footer>";

  // filter buttons
  document.querySelectorAll(".chip").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll(".chip").forEach(function (b) { b.classList.remove("on"); });
      btn.classList.add("on");
      const f = btn.getAttribute("data-filter");
      document.querySelectorAll("details.email").forEach(function (el) {
        el.hidden = !(f === "All" || el.getAttribute("data-risk") === f);
      });
    });
  });
}
</script>
</body>
</html>
"""


# ------------------------------------------------------------------
# THE SERVER
# ------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))


def data_with_pdf():
    data = dict(DATA)
    data["pdf"] = PDF_FILE if os.path.exists(os.path.join(HERE, PDF_FILE)) else ""
    return data


def render_page(embedded):
    """Fill the page. embedded=None for the server, or the data for the saved file."""
    text = "null" if embedded is None else json.dumps(embedded).replace("</", "<\\/")
    return PAGE.replace("__EMBEDDED__", text)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass                    # keep the Command Prompt menu clean (no request messages)

    def _send(self, code, content_type, body):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        pdf_path = os.path.join(HERE, PDF_FILE)
        if path in ("/", "/index.html"):
            self._send(200, "text/html; charset=utf-8", render_page(None).encode("utf-8"))
        elif path == "/data.json":
            self._send(200, "application/json; charset=utf-8", json.dumps(data_with_pdf()).encode("utf-8"))
        elif path == "/" + PDF_FILE and os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                self._send(200, "application/pdf", f.read())
        else:
            self._send(404, "text/plain; charset=utf-8", b"Not found")


def open_browser(url):
    """Open the page in the default browser (tries two ways on Windows)."""
    opened = False
    try:
        opened = webbrowser.open(url)
    except Exception:
        opened = False
    if not opened and hasattr(os, "startfile"):
        try:
            os.startfile(url)
        except Exception:
            pass


# ------------------------------------------------------------------
# COMMAND PROMPT VERSION
# ------------------------------------------------------------------
WIDTH = 78
CODES = {"red": "31", "amber": "33", "green": "32", "navy": "36", "bold": "1", "gray": "90"}
RISK_COLOR = {"Phishing": "red", "Suspicious": "amber", "Safe": "green"}
COLORS_ON = False


def enable_colors():
    """Turn on colours in the Windows 10/11 Command Prompt."""
    global COLORS_ON
    if os.name == "nt":
        os.system("")          # this empty command switches colour support on
    COLORS_ON = sys.stdout.isatty() and "NO_COLOR" not in os.environ


def paint(text, name):
    if not COLORS_ON:
        return text
    return "\033[%sm%s\033[0m" % (CODES[name], text)


def bar(count, total, width=22):
    filled = int(round(width * float(count) / total))
    return "#" * filled + "." * (width - filled)


def print_summary(d):
    emails = d["emails"]
    analyzed = [e for e in emails if not e["illustrative"]]
    total = len(analyzed)
    n_p = sum(1 for e in analyzed if e["risk"] == "Phishing")
    n_s = sum(1 for e in analyzed if e["risk"] == "Suspicious")
    n_safe = sum(1 for e in emails if e["risk"] == "Safe")

    print()
    print("=" * WIDTH)
    print(paint(d["title"].upper(), "navy"))
    print("Passive, read-only (no links clicked) | %s | Prepared by %s" % (d["date"], d["author"]))
    print("=" * WIDTH)
    print(paint("VERDICT: %d OF %d EMAILS ARE PHISHING" % (n_p, total), "red"))
    print()
    print("  Emails analyzed : %d (+ %d illustrative example)" % (total, len(emails) - total))
    print("  Phishing        : %s" % paint(str(n_p), "red"))
    print("  Suspicious      : %s" % paint(str(n_s), "amber"))
    print("  Safe (example)  : %s" % paint(str(n_safe), "green"))
    print("  Failed headers  : %d of %d emails with headers" % (d["authFailed"], d["withHeaders"]))

    print()
    print(paint("FINDINGS BY RISK", "bold"))
    print("  Phishing   " + paint(bar(n_p, total), "red") + "  %d" % n_p)
    print("  Suspicious " + paint(bar(n_s, total), "amber") + "  %d" % n_s)

    print()
    print(paint("WARNING SIGNS SEEN ACROSS THE EMAILS", "bold"))
    for sign in d["signs"]:
        print("  " + sign["label"])
        print("  [%s] %d / %d" % (bar(sign["count"], sign["of"]), sign["count"], sign["of"]))

    print()
    print(paint("EMAILS", "bold"))
    for i, e in enumerate(emails, 1):
        print("  %d. %-3s %-38s %s" % (i, e["id"], e["title"][:38], paint(e["risk"], RISK_COLOR[e["risk"]])))
    print("-" * WIDTH)


def show_email(d, number):
    e = d["emails"][number - 1]
    print()
    print(paint("%s  %s" % (e["id"], e["title"]), "bold") + "   [" + paint(e["risk"], RISK_COLOR[e["risk"]]) + "]")
    print("-" * WIDTH)
    for label, key in [("What it is", "what"), ("Evidence", "evidence"), ("Headers", "headers"),
                       ("Why it matters", "why"), ("What to do", "todo")]:
        print(textwrap.fill("%s: %s" % (label, e[key]), WIDTH, subsequent_indent="    "))
        print()


def show_actions(d):
    print()
    print(paint("ACTION PLAN", "bold"))
    for a in d["actions"]:
        print()
        print("  " + paint(a["title"], a["color"]))
        for item in a["items"]:
            print(textwrap.fill("- " + item, WIDTH, initial_indent="    ", subsequent_indent="      "))
    print()
    print(textwrap.fill("Key lesson: " + d["lesson"], WIDTH))
    print()
    print(textwrap.fill("Tools: " + d["tools"], WIDTH))
    print(textwrap.fill("Evidence files: " + ", ".join(d["files"]), WIDTH))


def menu_loop(d, url):
    n = len(d["emails"])
    print_summary(d)
    while True:
        try:
            cmd = input("\nType 1-%d (email), s (summary), a (action plan), o (open browser), q (quit): " % n)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        cmd = cmd.strip().lower()
        if cmd.startswith("e") and cmd[1:].isdigit():      # "e3" works like "3"
            cmd = cmd[1:]
        if cmd in ("q", "quit", "exit"):
            break
        elif cmd == "s":
            print_summary(d)
        elif cmd == "a":
            show_actions(d)
        elif cmd == "o":
            if url:
                open_browser(url)
                print("Opening", url)
            else:
                print("The browser version is not running. Start with:  python dashboard.py")
        elif cmd.isdigit() and 1 <= int(cmd) <= n:
            show_email(d, int(cmd))
        else:
            print("Please type a number from 1 to %d, or s, a, o, q." % n)


# ------------------------------------------------------------------
# START EVERYTHING
# ------------------------------------------------------------------
def start_server():
    """Start the browser version in the background. Returns (server, url) or (None, None)."""
    port = PORT
    while port < PORT + 10:                         # try 8000, 8001, ... if the port is busy
        try:
            server = HTTPServer(("127.0.0.1", port), Handler)
        except OSError:
            port += 1
            continue
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return server, "http://127.0.0.1:%d" % port
    return None, None


def save_html(d):
    """Save a copy that opens by double-click, without the server."""
    try:
        with open(os.path.join(HERE, "dashboard.html"), "w", encoding="utf-8") as f:
            f.write(render_page(d))
    except OSError:
        pass


def main():
    enable_colors()
    if "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__)
        return
    mode = "cmd" if "--cmd" in sys.argv else "web" if "--web" in sys.argv else "both"
    d = data_with_pdf()
    server, url = (None, None)

    if mode in ("web", "both"):
        save_html(d)
        server, url = start_server()
        if server is None:
            print("Could not start the browser version (ports 8000-8009 are busy).")
            print("You can still double-click dashboard.html to see the dashboard.")
        else:
            print("Browser dashboard running at:  " + url)
            print("If it does not open by itself, copy that address into Chrome.")
            threading.Timer(1.0, lambda: open_browser(url)).start()

    if mode == "web":
        if server is not None:
            print("Keep this window open. Press Ctrl+C to stop.")
            try:
                while True:
                    threading.Event().wait(1)
            except KeyboardInterrupt:
                print("\nStopped.")
    else:
        menu_loop(d, url)

    if server is not None:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
