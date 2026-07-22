import os
import sys
import time
import threading
import queue
from datetime import datetime
from typing import Optional

import requests
from colorama import init, Fore, Style
import pyfiglet

init(autoreset=True)

class HedefDmClear:
    def __init__(self, token: str = ""):
        self.token = token
        self.base_url = "https://discord.com/api/v9"
        self.headers = {
            "Authorization": token,
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.rate_limit_delay = 0.7  
        self.thread_count = 8
        self.my_id = None

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def banner(self):
        self.clear_screen()
        print(Fore.RED + pyfiglet.figlet_format("RedLineShare", font="slant"))
        print(Fore.CYAN + "╔══════════════════════════════════════════╗")
        print(Fore.CYAN + "║       Hedef DM Mesaj Silici              ║")
        print(Fore.CYAN + "║    Belirli Kullanıcıya Gönderilen DM'ler ║")
        print(Fore.CYAN + "╚══════════════════════════════════════════╝")
        if self.token:
            print(Fore.YELLOW + f" Token: {self.token[:20]}... | Kullanıcı ID: {self.my_id or '?'}")
        print(Fore.MAGENTA + "――――――――――――――――――――――――――――――――――――――――")

    def api_call(self, method, endpoint, **kwargs):
        """Rate limit yönetimli API isteği."""
        url = f"{self.base_url}{endpoint}"
        while True:
            resp = self.session.request(method, url, **kwargs)
            if resp.status_code == 429:
                retry_after = resp.json().get("retry_after", 1)
                print(Fore.YELLOW + f" [!] Rate limit -> {retry_after:.2f}s bekleniyor...")
                time.sleep(retry_after)
                continue
            return resp

    def fetch_my_id(self):
        """Token sahibinin ID'sini al."""
        if not self.token:
            print(Fore.RED + " [!] Önce token girin.")
            return None
        resp = self.api_call("GET", "/users/@me")
        if resp.status_code == 200:
            self.my_id = resp.json()["id"]
            return self.my_id
        else:
            print(Fore.RED + f" [-] Token geçersiz: {resp.status_code}")
            return None

    def find_dm_channel(self, target_user_id: str) -> Optional[str]:
        """Hedef kullanıcıyla olan DM kanalını bulur veya oluşturur."""
 
        resp = self.api_call("GET", "/users/@me/channels")
        if resp.status_code == 200:
            channels = resp.json()
            for ch in channels:
                if ch["type"] == 1:  
                    recipients = ch.get("recipients", [])
                    if any(r["id"] == target_user_id for r in recipients):
                        return ch["id"]
        resp = self.api_call("POST", "/users/@me/channels", json={"recipient_id": target_user_id})
        if resp.status_code in (200, 201):
            return resp.json()["id"]
        else:
            print(Fore.RED + f" [-] DM kanalı oluşturulamadı: {resp.status_code} {resp.text}")
            return None

    def get_my_messages(self, channel_id: str, limit: int = 100, before: Optional[str] = None) -> list:
        """Kanaldaki mesajları çeker, sadece token sahibine ait olanları döndürür."""
        params = {"limit": min(limit, 100)}
        if before:
            params["before"] = before
        resp = self.api_call("GET", f"/channels/{channel_id}/messages", params=params)
        if resp.status_code == 200:
            messages = resp.json()
            my_messages = [m for m in messages if m["author"]["id"] == self.my_id]
            return my_messages
        return []

    def collect_messages_to_delete(self, channel_id: str, max_count: int) -> list:
        """Silinecek mesaj ID'lerini toplar (max_count kadar)."""
        collected = []
        before = None
        while len(collected) < max_count:
            msgs = self.get_my_messages(channel_id, limit=100, before=before)
            if not msgs:
                break
            collected.extend(msgs)
            before = msgs[-1]["id"]
            time.sleep(0.2)  
            if len(collected) >= max_count:
                collected = collected[:max_count]
                break
        return [(m["id"], m["channel_id"]) for m in collected]

    def delete_message(self, channel_id: str, message_id: str) -> bool:
        """Tek mesaj siler, rate-limit yönetir."""
        resp = self.api_call("DELETE", f"/channels/{channel_id}/messages/{message_id}")
        if resp.status_code == 204:
            return True
        elif resp.status_code == 429:
            retry_after = resp.json().get("retry_after", 1)
            time.sleep(retry_after)
            return self.delete_message(channel_id, message_id)
        return False

    def delete_worker(self, task_queue: queue.Queue, results: list):
        while not task_queue.empty():
            ch_id, msg_id = task_queue.get()
            success = self.delete_message(ch_id, msg_id)
            results.append(success)
            time.sleep(self.rate_limit_delay)
            task_queue.task_done()

    def start_deletion(self, target_id: str, message_count: int):
        print(Fore.CYAN + f"\n[*] {target_id} kullanıcısıyla DM kanalı aranıyor...")
        dm_id = self.find_dm_channel(target_id)
        if not dm_id:
            print(Fore.RED + " [-] DM kanalı bulunamadı. Hedefle hiç mesajlaşmamış olabilirsiniz.")
            return

        print(Fore.GREEN + f" [+] DM kanalı bulundu: {dm_id}")
        print(Fore.CYAN + f" [*] Mesajlar toplanıyor (maks {message_count})...")
        messages_to_delete = self.collect_messages_to_delete(dm_id, message_count)

        total = len(messages_to_delete)
        if total == 0:
            print(Fore.YELLOW + " [!] Silinecek mesaj yok (bu kullanıcıya gönderdiğiniz mesaj bulunamadı).")
            return

        print(Fore.CYAN + f" [+] {total} mesaj bulundu.")
        onay = input(Fore.RED + f" [?] {total} mesaj silinsin mi? (E/H): ").strip().lower()
        if onay != "e":
            print(Fore.YELLOW + " [*] İptal edildi.")
            return

        task_queue = queue.Queue()
        for item in messages_to_delete:
            task_queue.put(item)

        results = []
        threads_list = []
        print(Fore.CYAN + f" [*] {self.thread_count} thread ile siliniyor...")
        for _ in range(self.thread_count):
            t = threading.Thread(target=self.delete_worker, args=(task_queue, results))
            t.start()
            threads_list.append(t)
        for t in threads_list:
            t.join()

        silinen = sum(results)
        print(Fore.GREEN + f" [+] Tamamlandı: {silinen}/{total} mesaj silindi.")

    def main_menu(self):
        while True:
            self.banner()
            if not self.token:
                print(Fore.WHITE + "[1] Token Gir")
            else:
                print(Fore.GREEN + f"[1] Token: {self.token[:15]}... (değiştir)")
            print(Fore.WHITE + "[2] Hedef Kullanıcı ID'si Gir ve Silme Başlat")
            print(Fore.WHITE + "[3] Çıkış")
            secim = input(Fore.CYAN + " Seçim: ").strip()
            if secim == "1":
                self.banner()
                self.token = input(Fore.WHITE + " Discord token: ").strip()
                self.headers["Authorization"] = self.token
                self.session.headers.update(self.headers)
                self.fetch_my_id()
                if self.my_id:
                    print(Fore.GREEN + " [+] Token geçerli.")
                time.sleep(1)
            elif secim == "2":
                if not self.token:
                    print(Fore.RED + " [!] Önce token girmelisiniz.")
                    time.sleep(1)
                    continue
                self.banner()
                hedef_id = input(Fore.WHITE + " Hedef kullanıcı ID'si: ").strip()
                if not hedef_id.isdigit():
                    print(Fore.RED + " [!] Geçersiz ID (sadece sayı).")
                    time.sleep(1)
                    continue
                try:
                    miktar = int(input(Fore.WHITE + " Kaç mesaj silinsin? (0=tümü): ").strip())
                except ValueError:
                    print(Fore.RED + " [!] Sayı girin.")
                    time.sleep(1)
                    continue
                if miktar == 0:
                    miktar = 99999  
                self.start_deletion(hedef_id, miktar)
                input(Fore.YELLOW + "\n Ana menüye dönmek için ENTER...")
            elif secim == "3":
                print(Fore.RED + " Çıkış...")
                sys.exit(0)
            else:
                print(Fore.RED + " Geçersiz seçim.")
                time.sleep(1)

if __name__ == "__main__":
    try:
        import colorama, pyfiglet, requests
    except ImportError:
        print("Eksik kütüphaneler: pip install colorama pyfiglet requests")
        sys.exit(1)
    app = HedefDmClear()
    app.main_menu()
