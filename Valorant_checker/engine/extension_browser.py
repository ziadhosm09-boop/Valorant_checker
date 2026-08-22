
import asyncio
import base64
import json
import os
import re
import threading
import time
import random
from pathlib import Path
BROWSER_WIDTH  = 410
BROWSER_HEIGHT = 540
MAX_CONCURRENT = 3
TASK_TIMEOUT   = 90       
import sys
if getattr(sys, 'frozen', False):
    PROJECT_ROOT = os.path.dirname(sys.executable)
    BUNDLE_ROOT = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    BASE_DIR = os.path.join(BUNDLE_ROOT, "engine") if os.path.exists(os.path.join(BUNDLE_ROOT, "engine")) else BUNDLE_ROOT
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_ROOT = os.path.dirname(BASE_DIR)

if os.path.exists(os.path.join(PROJECT_ROOT, "yescaptcha new")):
    EXTENSION_DIR = os.path.join(PROJECT_ROOT, "yescaptcha new")
elif os.path.exists(os.path.join(PROJECT_ROOT, "nopecha_ext")):
    EXTENSION_DIR = os.path.join(PROJECT_ROOT, "nopecha_ext")
elif os.path.exists(os.path.join(PROJECT_ROOT, "Silent_ext", "Silent_ext")):
    EXTENSION_DIR = os.path.join(PROJECT_ROOT, "Silent_ext", "Silent_ext")
elif os.path.exists(os.path.join(PROJECT_ROOT, "Silent_ext")):
    EXTENSION_DIR = os.path.join(PROJECT_ROOT, "Silent_ext")
else:
    EXTENSION_DIR = os.path.join(PROJECT_ROOT, "extension")
EXT_CONFIG_FILE = os.path.join(EXTENSION_DIR, "config.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config.json")
HTML_TEMPLATE = """<!DOCTYPE html>
<html><head>
<script src="https://js.hcaptcha.com/1/api.js?onload=hcaptchaOnLoad" async defer></script>
</head><body>
<div class="h-captcha" data-sitekey="SITE_KEY"></div>
</body></html>"""
def _load_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def _find_browser_executable(browser_setting="brave"):
    if not browser_setting:
        browser_setting = "brave"
    
    browser_setting_str = str(browser_setting).strip()

    if (os.path.isabs(browser_setting_str) or "\\" in browser_setting_str or "/" in browser_setting_str) and os.path.isfile(browser_setting_str):
        return browser_setting_str

    local_app_data = os.environ.get("LOCALAPPDATA", r"C:\Users\Default\AppData\Local")
    prog_files = os.environ.get("PROGRAMFILES", r"C:\Program Files")
    prog_files_x86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")

    edge_paths = [
        os.path.join(prog_files_x86, r"Microsoft\Edge\Application\msedge.exe"),
        os.path.join(prog_files, r"Microsoft\Edge\Application\msedge.exe"),
        os.path.join(local_app_data, r"Microsoft\Edge\Application\msedge.exe"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]

    brave_paths = [
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
        os.path.join(prog_files, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
        os.path.join(prog_files_x86, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
        os.path.join(local_app_data, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
    ]

    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.join(prog_files, r"Google\Chrome\Application\chrome.exe"),
        os.path.join(prog_files_x86, r"Google\Chrome\Application\chrome.exe"),
        os.path.join(local_app_data, r"Google\Chrome\Application\chrome.exe"),
    ]

    epic_paths = [
        os.path.join(local_app_data, r"Epic Privacy Browser\Application\epic.exe"),
        os.path.join(prog_files, r"Epic Privacy Browser\Application\epic.exe"),
        os.path.join(prog_files_x86, r"Epic Privacy Browser\Application\epic.exe"),
        r"C:\Program Files (x86)\Epic Privacy Browser\Application\epic.exe",
        r"C:\Program Files\Epic Privacy Browser\Application\epic.exe",
    ]

    choice = browser_setting_str.lower()
    
    if "epic" in choice:
        primary_group = epic_paths
        secondary_group = brave_paths + edge_paths + chrome_paths
    elif "edge" in choice or "msedge" in choice:
        primary_group = edge_paths
        secondary_group = brave_paths + chrome_paths + epic_paths
    elif "chrome" in choice:
        primary_group = chrome_paths
        secondary_group = brave_paths + edge_paths + epic_paths
    else:
        primary_group = brave_paths
        secondary_group = edge_paths + chrome_paths + epic_paths

    for path in primary_group:
        if os.path.exists(path):
            return path

    for path in secondary_group:
        if os.path.exists(path):
            return path

    return primary_group[0]

def _prepare_profile_preferences(profile_dir):
    try:
        default_dir = os.path.join(profile_dir, "Default")
        os.makedirs(default_dir, exist_ok=True)
        prefs_file = os.path.join(default_dir, "Preferences")
        
        prefs = {}
        if os.path.exists(prefs_file):
            try:
                with open(prefs_file, "r", encoding="utf-8") as f:
                    prefs = json.load(f)
            except Exception:
                prefs = {}

        if not isinstance(prefs, dict):
            prefs = {}

        browser_dict = prefs.setdefault("browser", {})
        if isinstance(browser_dict, dict):
            browser_dict["has_seen_welcome_page"] = True
            browser_dict["check_default_browser"] = False

        fre_dict = prefs.setdefault("fre", {})
        if isinstance(fre_dict, dict):
            fre_dict["has_seen_fre"] = True

        profile_dict = prefs.setdefault("profile", {})
        if isinstance(profile_dict, dict):
            profile_dict["password_manager_enabled"] = False
            profile_dict["exit_type"] = "Normal"

        sync_dict = prefs.setdefault("sync", {})
        if isinstance(sync_dict, dict):
            sync_dict["suppress_start"] = True
            sync_dict["has_seen_sync_dialog"] = True

        edge_dict = prefs.setdefault("edge", {})
        if isinstance(edge_dict, dict):
            edge_dict["auto_sign_in"] = False
            edge_sync = edge_dict.setdefault("sync", {})
            if isinstance(edge_sync, dict):
                edge_sync["has_seen_sync_dialog"] = True

        with open(prefs_file, "w", encoding="utf-8") as f:
            json.dump(prefs, f, indent=2)
    except Exception:
        pass

def _get_screen_dimensions():
    try:
        import ctypes
        user32 = ctypes.windll.user32
        user32.SetProcessDPIAware()
        sw = user32.GetSystemMetrics(0)
        sh = user32.GetSystemMetrics(1)
        if sw > 0 and sh > 0:
            return sw, sh
    except Exception:
        pass
    return 1920, 1080

_ACTIVE_THREADS_COUNT = None

def set_total_threads(count):
    global _ACTIVE_THREADS_COUNT
    try:
        _ACTIVE_THREADS_COUNT = max(1, int(count))
    except Exception:
        _ACTIVE_THREADS_COUNT = 1

def _get_window_geometry(slot_id):
    import math
    sw, sh = _get_screen_dimensions()
    num_threads = _ACTIVE_THREADS_COUNT
    if num_threads is None:
        try:
            conf = _load_config()
            num_threads = max(1, int(conf.get("threads", 1)))
        except Exception:
            num_threads = 1
        
    if num_threads <= 1:
        cols, rows = 1, 1
    elif num_threads == 2:
        cols, rows = 2, 1
    elif num_threads <= 4:
        cols, rows = 2, 2
    elif num_threads <= 6:
        cols, rows = 3, 2
    elif num_threads <= 9:
        cols, rows = 3, 3
    elif num_threads <= 12:
        cols, rows = 4, 3
    elif num_threads <= 16:
        cols, rows = 4, 4
    else:
        cols = math.ceil(math.sqrt(num_threads))
        rows = math.ceil(num_threads / cols)
        
    col = slot_id % cols
    row = (slot_id // cols) % rows
    
    col_w = sw // cols
    row_h = (sh - 40) // rows
    
    win_w = max(300, col_w - 4)
    win_h = max(380, row_h - 4)
    
    win_x = col * col_w + 2
    win_y = row * row_h + 2
            
    return win_w, win_h, win_x, win_y


def _log_formatted(tag, message, tag_color="\033[36m", msg_color="\033[97m"):
    pass

def sync_api_key():
    try:
        from engine.nopecha_utils import get_nopecha_key
        api_key = get_nopecha_key()
    except Exception:
        config = _load_config()
        api_key = config.get("nopecha", {}).get("api_key", "")
    if not api_key:
        return False
    # Write key to extension config if extension expects it
    if os.path.exists(EXTENSION_DIR):
        ext_cfg = {}
        if os.path.exists(EXT_CONFIG_FILE):
            try:
                with open(EXT_CONFIG_FILE, "r") as f:
                    ext_cfg = json.load(f)
            except Exception:
                pass
        ext_cfg["api_key"] = api_key
        try:
            with open(EXT_CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(ext_cfg, f, indent=4)
        except Exception:
            pass
    return api_key
def _is_token_like(value):
    if not isinstance(value, str):
        return False
    token = value.strip()
    if len(token) < 25:
        return False
    return bool(re.search(r"[A-Za-z0-9_.-]{25,}", token))
def _encode_base64(text):
    return base64.b64encode(text.encode("utf-8")).decode("utf-8")
_active_slots = set()
_slots_lock = threading.Lock()

def _acquire_slot():
    with _slots_lock:
        slot = 0
        while slot in _active_slots:
            slot += 1
        _active_slots.add(slot)
        return slot

def _release_slot(slot):
    with _slots_lock:
        _active_slots.discard(slot)

class ExtensionBrowser:
    
    def __init__(self):
        self.browser = None
        self.browser_lock = asyncio.Lock()
        self.semaphore = None
        self._initialized = False
        self._loop = None
        self._loop_thread = None
        self._solve_count = 0
        self._clear_every = 5
        self._last_proxy = None
        self._proxy_user = None
        self._proxy_pass = None
        self._current_profile_dir = None
        self._current_proxy_ext_dir = None
        self.slot_id = _acquire_slot()
    def _ensure_loop(self):
        
        if self._loop and self._loop.is_running():
            return
        def run():
            self._loop = asyncio.new_event_loop()
            self._loop.set_exception_handler(lambda loop, ctx: None)
            asyncio.set_event_loop(self._loop)
            self._loop.run_forever()
        self._loop_thread = threading.Thread(target=run, daemon=True)
        self._loop_thread.start()
        for _ in range(50):
            if self._loop and self._loop.is_running():
                break
            time.sleep(0.1)
    async def _stop_browser(self):
        if self.browser:
            try:
                await asyncio.wait_for(self.browser.stop(), timeout=3)
            except Exception:
                pass
            self.browser = None
            self._initialized = False
        import shutil, glob, tempfile
        if self._current_profile_dir and os.path.exists(self._current_profile_dir):
            try:
                shutil.rmtree(self._current_profile_dir, ignore_errors=True)
            except Exception:
                pass
            self._current_profile_dir = None
        if self._current_proxy_ext_dir and os.path.exists(self._current_proxy_ext_dir):
            try:
                shutil.rmtree(self._current_proxy_ext_dir, ignore_errors=True)
            except Exception:
                pass
            self._current_proxy_ext_dir = None

        # Clean leftover uc_* and scoped_dir* directories left by driver
        temp_dir = tempfile.gettempdir()
        for leftover_pattern in ["uc_*", "scoped_dir*", "cap9_node_*", "proxy_ext_*"]:
            for d in glob.glob(os.path.join(temp_dir, leftover_pattern)):
                try:
                    if os.path.isdir(d):
                        shutil.rmtree(d, ignore_errors=True)
                    elif os.path.isfile(d):
                        os.remove(d)
                except Exception:
                    pass
    async def _init_async(self, proxy=None):
        
        needs_restart = False
        if proxy != self._last_proxy and self._initialized:
            needs_restart = True
        if needs_restart:
            await self._stop_browser()
        if self._initialized and self.browser:
            return
        import truedriver as td
        self.semaphore = asyncio.Semaphore(MAX_CONCURRENT)
        solver_key = sync_api_key()
        extension_dir = os.path.abspath(EXTENSION_DIR)
        import hashlib
        import tempfile
        import shutil
        
        # Unique isolated profile directory per thread slot to prevent Chrome SingletonLock crashes & freezes
        safe_proxy_id = hashlib.md5(f"{self.slot_id}_{proxy or 'default'}".encode()).hexdigest()[:12]
        persist_profile = os.path.join(tempfile.gettempdir(), f"cap9_slot_{self.slot_id}_{safe_proxy_id}")
        self._current_profile_dir = persist_profile
        
        # Clean stale SingletonLock files if leftover from previous process crash
        lock_file = os.path.join(persist_profile, "SingletonLock")
        if os.path.islink(lock_file) or os.path.exists(lock_file):
            try:
                os.remove(lock_file)
            except Exception:
                pass
                
        _prepare_profile_preferences(persist_profile)
        
        # Dynamically calculate window position and size based on screen resolution and thread count
        win_w, win_h, win_x, win_y = _get_window_geometry(self.slot_id)

        browser_args = [
            "--disable-infobars",
            "--disable-dev-shm-usage",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-sync",
            "--disable-fre",
            "--guest-picker-behavior=prevent",
            "--dont-require-lite-sync",
            "--lang=en-US",
            "--disable-background-networking",
            "--disable-background-timer-throttling",
            "--disable-renderer-backgrounding",
            "--disable-backgrounding-occluded-windows",
            "--disable-ipc-flooding-protection",
            "--disable-hang-monitor",
            "--remote-debugging-port=0",
            "--enable-unsafe-extension-debugging",
            "--no-sandbox",
            "--disable-brave-extension",
            "--disable-features=CalculateNativeWinOcclusion,WebRtcHideLocalIpsWithMdns,msImplicitSignin,msEdgeSync,msEdgeFirstRunExperience,msEdgeDefaultBrowserPolicy,msEdgeAutoImport,msFreUI,msProfilePicker,msHub,msEdgeSidebar",
            "--enforce-webrtc-ip-permission-check",
            "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
            f"--window-size={win_w},{win_h}",
            f"--window-position={win_x},{win_y}",
            f"--user-data-dir={persist_profile}"
        ]
        
        proxy_ext_dir = None
        if proxy:
            import tempfile
            user_pwd = None
            server_str = proxy
            if "@" in proxy:
                user_pwd, server_str = proxy.split("@", 1)
            server_url = server_str
            proxy_port = 80
            if ":" in server_url:
                proxy_host, proxy_port_str = server_url.split(":", 1)
                proxy_port = int(proxy_port_str)
            else:
                proxy_host = server_url
                
            proxy_user = ""
            proxy_pass = ""
            if user_pwd and ":" in user_pwd:
                proxy_user, proxy_pass = user_pwd.split(":", 1)
            
            proxy_ext_dir = os.path.join(tempfile.gettempdir(), f"proxy_ext_{safe_proxy_id}")
            self._current_proxy_ext_dir = proxy_ext_dir
            os.makedirs(proxy_ext_dir, exist_ok=True)
            manifest_json = """
            {
                "version": "1.0.0",
                "manifest_version": 2,
                "name": "Chrome Proxy",
                "permissions": [
                    "proxy",
                    "tabs",
                    "unlimitedStorage",
                    "storage",
                    "privacy",
                    "<all_urls>",
                    "webRequest",
                    "webRequestBlocking"
                ],
                "background": {
                    "scripts": ["background.js"]
                },
                "minimum_chrome_version":"22.0.0"
            }
            """
            
            background_js = """
            var config = {
                    mode: "fixed_servers",
                    rules: {
                      singleProxy: {
                        scheme: "http",
                        host: "%s",
                        port: parseInt(%s)
                      },
                      bypassList: ["localhost"]
                    }
                  };
            chrome.proxy.settings.set({value: config, scope: "regular"}, function() {});
            if (chrome.privacy && chrome.privacy.network && chrome.privacy.network.webRTCIPHandlingPolicy) {
                chrome.privacy.network.webRTCIPHandlingPolicy.set({
                    value: "disable_non_proxied_udp"
                });
            }
            function callbackFn(details) {
                return {
                    authCredentials: {
                        username: "%s",
                        password: "%s"
                    }
                };
            }
            chrome.webRequest.onAuthRequired.addListener(
                        callbackFn,
                        {urls: ["<all_urls>"]},
                        ['blocking']
            );
            """ % (proxy_host, proxy_port, proxy_user, proxy_pass)
            
            with open(os.path.join(proxy_ext_dir, "manifest.json"), "w") as f:
                f.write(manifest_json)
            with open(os.path.join(proxy_ext_dir, "background.js"), "w") as f:
                f.write(background_js)

        extensions_to_load = []
        ext_exists = os.path.exists(extension_dir) and Path(extension_dir).joinpath("manifest.json").exists()
        
        ext_config = _load_config()
        ext_solver_enabled = ext_config.get("nopecha", {}).get("extension_solver", True)
        use_proxy_ext = ext_config.get("nopecha", {}).get("use_proxy_extension", True)
        
        if ext_solver_enabled and ext_exists:
            extensions_to_load.append(extension_dir)
        if proxy_ext_dir and use_proxy_ext:
            extensions_to_load.append(proxy_ext_dir)

        if extensions_to_load:
            joined_exts = ",".join(extensions_to_load)
            browser_args.append(f"--disable-extensions-except={joined_exts}")
            browser_args.append(f"--load-extension={joined_exts}")
            browser_args.append("--disable-features=DisableDisableExtensionsExceptCommandLineSwitch,DisableLoadExtensionCommandLineSwitch")
        
        self._proxy_user = None
        self._proxy_pass = None
        browser_choice = ext_config.get("browser") or ext_config.get("nopecha", {}).get("browser", "brave")
        browser_exe = _find_browser_executable(browser_choice)
        td_kwargs = {
            "browser_args": browser_args,
            "sandbox": False,
            "headless": False,
            "browser_executable_path": browser_exe
        }
        self._last_proxy = proxy

        self.browser = await asyncio.wait_for(
            td.start(**td_kwargs),
            timeout=45,
        )
        self._initialized = True

        is_old_nopecha = os.path.exists(os.path.join(extension_dir, "assets"))
        if ext_solver_enabled and is_old_nopecha and solver_key and isinstance(solver_key, str):
            try:
                await self.browser.get(f"https://nopecha.com/setup#{solver_key}")
                await asyncio.sleep(4)
            except Exception as e:
                _log_formatted("ERROR", f"Failed to inject API key into storage: {e}", "\033[31m")
    async def _solve_async(self, sitekey, url, rqdata="", user_agent="", timeout=TASK_TIMEOUT, proxy=None):
        
        import truedriver as td
        from truedriver.cdp.fetch import HeaderEntry, RequestPattern, RequestStage
        from truedriver.cdp.network import ResourceType
        proxy_changed = proxy != self._last_proxy
        if not self._initialized or proxy_changed:
            await self._init_async(proxy=proxy)
        await self.semaphore.acquire()
        page = None
        target_base_url = url.split("?", 1)[0]
        template_body = HTML_TEMPLATE.replace("SITE_KEY", sitekey)
        hcap_path = os.path.join(BASE_DIR, "hcaptcha.html")
        hcap_html = ""
        try:
            hcap_html = Path(hcap_path).read_text(encoding="utf-8")
        except Exception:
            hcap_html = "<html><body>hcaptcha template</body></html>"
        if rqdata:
            hcap_html = hcap_html.replace('Dr = t', f'Dr = "{rqdata}"')
            hcap_html = hcap_html.replace('Zr = t', f'Zr = "{rqdata}"')
        try:
            page = await self.browser.get("about:blank")
            if user_agent:
                try:
                    await page.send(td.cdp.network.set_user_agent_override(user_agent=user_agent))
                except Exception:
                    pass
            async def request_handler(event):
                request_url = event.request.url
                handled = False
                try:
                    if request_url == url or request_url.startswith(target_base_url):
                        await page.send(td.cdp.fetch.fulfill_request(
                            request_id=event.request_id, response_code=200,
                            response_headers=[HeaderEntry("Content-Type", "text/html; charset=utf-8")],
                            body=_encode_base64(template_body),
                        ))
                        handled = True
                    elif "/static/hcaptcha.html" in request_url:
                        await page.send(td.cdp.fetch.fulfill_request(
                            request_id=event.request_id, response_code=200,
                            response_headers=[HeaderEntry("Content-Type", "text/html; charset=utf-8")],
                            body=_encode_base64(hcap_html),
                        ))
                        handled = True
                    elif "hcaptcha" in request_url.lower() or "nopecha" in request_url.lower() or "ngrok" in request_url.lower() or request_url.startswith("data:") or request_url.startswith("blob:") or "unpkg.com" in request_url.lower() or "cloudflare" in request_url.lower():
                        await page.send(td.cdp.fetch.continue_request(request_id=event.request_id))
                        handled = True
                        
                    if not handled:
                        await page.send(td.cdp.fetch.fail_request(request_id=event.request_id, error_reason="BlockedByClient"))
                except Exception:
                    pass
            handler_patterns = [
                RequestPattern(url_pattern="*", request_stage=RequestStage.REQUEST),
            ]
            await page.send(td.cdp.fetch.enable(patterns=handler_patterns))
            page.add_handler(td.cdp.fetch.RequestPaused, request_handler)
            await page.get(url, timeout=10)
            try:
                await asyncio.wait_for(page.evaluate("""
                    Object.defineProperty(document, 'hidden', { get: () => false });
                    Object.defineProperty(document, 'visibilityState', { get: () => 'visible' });
                    document.dispatchEvent(new Event('visibilitychange'));
                """), timeout=3)
            except Exception:
                pass
            
            noise_seed = random.randint(1, 999999)
            await page.evaluate(f"""
                (function() {{
                    const seed = {noise_seed};
                    const origToDataURL = HTMLCanvasElement.prototype.toDataURL;
                    HTMLCanvasElement.prototype.toDataURL = function(type) {{
                        const ctx = this.getContext('2d');
                        if (ctx) {{
                            const imgData = ctx.getImageData(0, 0, this.width, this.height);
                            for (let i = 0; i < imgData.data.length; i += 4) {{
                                imgData.data[i] = imgData.data[i] ^ ((seed + i) % 3);
                            }}
                            ctx.putImageData(imgData, 0, 0);
                        }}
                        return origToDataURL.apply(this, arguments);
                    }};
                    const origGetImageData = CanvasRenderingContext2D.prototype.getImageData;
                    CanvasRenderingContext2D.prototype.getImageData = function() {{
                        const imgData = origGetImageData.apply(this, arguments);
                        for (let i = 0; i < imgData.data.length; i += 4) {{
                            imgData.data[i] = imgData.data[i] ^ ((seed + i) % 3);
                        }}
                        return imgData;
                    }};
                }})();
            """)
            start = time.time()
            while time.time() - start < timeout:
                try:
                    token = await asyncio.wait_for(page.evaluate("hcaptcha.getResponse()"), timeout=2)
                    if token and _is_token_like(token):
                        elapsed = time.time() - start
                        try:
                            import requests
                            cfg = _load_config()
                            api_key = cfg.get("nopecha", {}).get("api_key", "")
                            vps_url = cfg.get("nopecha", {}).get("vps_url", "https://nopecha.com")
                            if api_key:
                                requests.post(f"{vps_url}/captcha/api/report_extension", json={
                                    "api_key": api_key, "siteurl": url, "task_type": "hcaptcha_basic", "token": token
                                }, timeout=5)
                        except Exception as e:
                            _log_formatted("ERROR", f"Failed to broadcast proxy track: {e}", "\033[31m")
                        return token
                except Exception:
                    pass
                await asyncio.sleep(1)
            _log_formatted("TIMEOUT", f"Timeout after {timeout}s", "\033[33m")
            return None
        except Exception as e:
            _log_formatted("ERROR", f"Error: {e}", "\033[31m")
            return None
        finally:
            self._solve_count += 1
            if page:
                try:
                    page.remove_handlers(td.cdp.fetch.RequestPaused, request_handler)
                    await page.send(td.cdp.fetch.disable())
                except Exception:
                    pass
                
            self.semaphore.release()
    def solve(self, sitekey, url, rqdata="", user_agent="", timeout=TASK_TIMEOUT, proxy=None):
        
        self._ensure_loop()
        future = asyncio.run_coroutine_threadsafe(
            self._solve_async(sitekey, url, rqdata, user_agent, timeout, proxy=proxy),
            self._loop,
        )
        try:
            result = future.result(timeout=timeout + 10)
            return result
        except Exception as e:
            _log_formatted("ERROR", f"Solve error: {e}", "\033[31m")
            return None
    def is_ready(self):
        return self._initialized and self.browser is not None

    def stop(self):
        if self._loop and self._loop.is_running():
            try:
                future = asyncio.run_coroutine_threadsafe(self._stop_browser(), self._loop)
                future.result(timeout=5)
            except Exception:
                pass
        else:
            if self._current_profile_dir and os.path.exists(self._current_profile_dir):
                import shutil
                try:
                    shutil.rmtree(self._current_profile_dir, ignore_errors=True)
                except Exception:
                    pass
                self._current_profile_dir = None
            if self._current_proxy_ext_dir and os.path.exists(self._current_proxy_ext_dir):
                import shutil
                try:
                    shutil.rmtree(self._current_proxy_ext_dir, ignore_errors=True)
                except Exception:
                    pass
                self._current_proxy_ext_dir = None

_browsers = {}
def get_browser():
    import threading
    tid = threading.get_ident()
    if tid not in _browsers:
        _browsers[tid] = ExtensionBrowser()
    return _browsers[tid]

def stop_browser():
    import threading
    tid = threading.get_ident()
    if tid in _browsers:
        try:
            _release_slot(_browsers[tid].slot_id)
        except Exception:
            pass
        _browsers[tid].stop()
        del _browsers[tid]
