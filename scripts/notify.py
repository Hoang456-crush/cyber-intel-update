#!/usr/bin/env python3
"""
scripts/notify.py
Sends notification alerts to Telegram or Discord if environment variables are set.
Safe execution: If credentials are not set, it exits gracefully without error.
"""

import os
import sys
import json
import datetime
import urllib.request
from pathlib import Path

def main():
    telegram_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    telegram_chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    discord_webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()

    if not (telegram_token and telegram_chat_id) and not discord_webhook:
        print("[ℹ️] No notification secrets configured (TELEGRAM_BOT_TOKEN or DISCORD_WEBHOOK_URL). Skipping notification.")
        return

    base_dir = Path(__file__).resolve().parent.parent
    cache_file = base_dir / ".agents" / "skills" / "daily-security-digest" / "cache" / "latest_intel.json"
    
    intel = {}
    if cache_file.exists():
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                intel = json.load(f)
        except Exception as e:
            print(f"[!] Warning reading intel cache: {e}")

    counts = intel.get("summary_counts", {})
    actionable_cves = len(intel.get("top_actionable_cves", []))
    h1_count = len(intel.get("bug_bounty_disclosures", {}).get("hackerone", []))
    ai_count = len(intel.get("ai_security_news", []))
    collected_raw = intel.get("collected_at", "")
    collected_at = collected_raw[:16].replace("T", " ")
    now_dt = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
    month_label = f"Tháng {now_dt.month:02d}/{now_dt.year}"

    title = "🛡️ [Cyber Intel & Bug Bounty Hub] Cập Nhật Dữ Liệu Mới"
    page_url = "https://Hoang456-crush.github.io/cyber-intel-update/"
    
    msg_lines = [
        f"<b>{title}</b>",
        f"⏰ <i>Thời gian: {collected_at} ({month_label})</i>",
        "",
        f"🔥 <b>Actionable CVEs (Top PoC):</b> {actionable_cves} lỗ hổng",
        f"🎯 <b>HackerOne Disclosures:</b> {h1_count} báo cáo (10 Mới + 50 Top)",
        f"🤖 <b>AI Security Alerts:</b> {ai_count} cảnh báo LLM/AI",
        "",
        f"🔗 <b>Xem chi tiết ngay:</b> <a href='{page_url}'>{page_url}</a>"
    ]
    formatted_msg = "\n".join(msg_lines)

    # 1. Telegram
    if telegram_token and telegram_chat_id:
        try:
            tg_url = f"https://api.telegram.org/bot{telegram_token}/sendMessage"
            payload = json.dumps({
                "chat_id": telegram_chat_id,
                "text": formatted_msg,
                "parse_mode": "HTML",
                "disable_web_page_preview": False
            }).encode("utf-8")
            req = urllib.request.Request(tg_url, data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                print(f"[✓] Telegram notification sent successfully! Status: {resp.status}")
        except Exception as e:
            print(f"[!] Telegram notification failed: {e}")

    # 2. Discord
    if discord_webhook:
        try:
            discord_payload = json.dumps({
                "content": f"**{title}**\n⏰ {collected_at}\n\n🔥 **Actionable CVEs:** {actionable_cves}\n🎯 **Bug Bounty Disclosures:** {h1_count}\n🤖 **AI Security Alerts:** {ai_count}\n\n🌐 **Xem ngay tại:** {page_url}"
            }).encode("utf-8")
            req = urllib.request.Request(discord_webhook, data=discord_payload, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                print(f"[✓] Discord notification sent successfully! Status: {resp.status}")
        except Exception as e:
            print(f"[!] Discord notification failed: {e}")

if __name__ == "__main__":
    main()
