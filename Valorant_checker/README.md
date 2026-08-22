# ⚡ Valorant & Riot Account Checker

A fast, multithreaded Riot Games (Valorant & League of Legends) Account Checker built with `curl_cffi` for impersonating Chrome TLS fingerprints and hCaptcha solver support.

## 💬 Contact & Support / للتواصل والدعم

[![Discord User](https://img.shields.io/badge/Discord-owomario-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/jfp6RBURvC)
[![Telegram](https://img.shields.io/badge/Telegram-@owo__mario-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/owo_mario)
[![Discord Server](https://img.shields.io/badge/Discord_Server-Join_Community-7289DA?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/jfp6RBURvC)

- 🎮 **Discord User**: `owomario`
- ✈️ **Telegram**: [@owo_mario](https://t.me/owo_mario)
- 🌐 **Discord Server**: [Join Community Server](https://discord.gg/jfp6RBURvC)

---

## 🚀 Features
- **TLS Impersonation**: High request success rate using Chrome TLS fingerprints.
- **Multithreaded**: Supports checking multiple accounts simultaneously.
- **Valorant & LoL Support**: Checks levels, competitive ranks, VP, RP, Kingdom Credits, and full inventory skins.
- **Region Auto-Detection**: Detects account region (EUW, EUNE, NA, BR, AP, TR, etc.).
- **Automatic hCaptcha Handling**: Integrates browser solver for hCaptcha challenges.

## 📦 Requirements
- Python 3.8+
- Microsoft Edge, Google Chrome, or Brave browser installed.

## 🔧 Installation

1. Clone the repository:
```bash
git clone https://github.com/ziadhosm09-boop/Valorant_checker.git
cd Valorant_checker
```

2. Install python dependencies:
```bash
pip install -r requirements.txt
```

3. Add your accounts to `accounts.txt`:
```text
username:password
```

4. (Optional) Add HTTP/SOCKS5 proxies to `proxies.txt`:
```text
ip:port:user:pass
```

## ▶️ Usage

Run the checker script:
```bash
python checker.py
```

Results will be automatically saved to `hits.txt`, `unverified_emails.txt`, and `banned.txt`.
