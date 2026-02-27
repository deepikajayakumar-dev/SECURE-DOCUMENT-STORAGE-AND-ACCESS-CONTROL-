import tkinter as tk
from tkinter import filedialog, messagebox
import os
from blockchain import Blockchain
from ipfs_utils import *

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Secure IPFS File Manager")
        self.root.geometry("400x300")
        self.root.configure(bg="#121212")

        tk.Label(
            root, text="Secure IPFS Storage ",
            fg="white", bg="#121212", font=("Arial", 18, "bold")
        ).pack(pady=20)

        tk.Button(
            root, text="Upload Document",
            bg="#1976d2", fg="white", width=20,
            command=self.open_upload
        ).pack(pady=10)

        tk.Button(
            root, text="Download Document",
            bg="#388e3c", fg="white", width=20,
            command=self.open_download
        ).pack(pady=10)

    def open_upload(self):
        UploadWindow()

    def open_download(self):
        DownloadWindow()


class UploadWindow:
    def __init__(self):
        self.blockchain = Blockchain()
        self.top = tk.Toplevel()
        self.top.title("Upload File")
        self.top.geometry("600x400")
        self.top.configure(bg="#121212")
        self.file_path = None

        tk.Label(self.top, text="UPLOAD DOCUMENT", font=("Arial", 18, "bold"), fg="white", bg="#121212").pack(pady=20)
        tk.Label(self.top, text="Sender Name", fg="white", bg="#121212").pack()
        self.sender_entry = tk.Entry(self.top, width=50)
        self.sender_entry.pack(pady=5)

        tk.Label(self.top, text="Receiver Name", fg="white", bg="#121212").pack()
        self.receiver_entry = tk.Entry(self.top, width=50)
        self.receiver_entry.pack(pady=5)

        tk.Label(self.top, text="Secret Key", fg="white", bg="#121212").pack()
        self.key_entry = tk.Entry(self.top, width=50, show="*")
        self.key_entry.pack(pady=5)

        tk.Button(self.top, text="Choose File", bg="#424242", fg="white", command=self.choose_file).pack(pady=8)
        self.file_label = tk.Label(self.top, text="No file chosen", fg="white", bg="#121212")
        self.file_label.pack()

        tk.Button(self.top, text="Upload ", bg="#1e88e5", fg="white", width=20, command=self.upload_file).pack(pady=15)

    def choose_file(self):
        self.file_path = filedialog.askopenfilename()
        if self.file_path:
            self.file_label.config(text=os.path.basename(self.file_path))

    def upload_file(self):
        sender = self.sender_entry.get()
        receiver = self.receiver_entry.get()
        key = self.key_entry.get()
        if not sender or not receiver or not key or not self.file_path:
            messagebox.showerror("Error", "All fields required!")
            return

        try:
            # Encrypt file
            enc_path = encrypt_file(self.file_path, key)

            # Store encrypted file separately
            os.makedirs("encrypted_files", exist_ok=True)
            saved_enc_path = os.path.join("encrypted_files", os.path.basename(enc_path))
            os.replace(enc_path, saved_enc_path)

            messagebox.showinfo("Please Wait", "Encrypting and uploading to Pinata IPFS...")

            # Upload encrypted file to IPFS (Pinata)
            ipfs_hash = upload_to_ipfs(saved_enc_path)

            # Hash the secret key
            secret_hash = hash_secret(key)
            block = self.blockchain.add_file_record(sender, receiver, ipfs_hash, secret_hash)

            messagebox.showinfo(
                "Success",
                f" Uploaded Successfully!\n\n"
                f"IPFS CID: {ipfs_hash}\n"
                f"Block Index: {block['index']}\n"
                f"Encrypted file saved at:\n{saved_enc_path}"
            )
        except Exception as e:
            messagebox.showerror("Upload Failed", str(e))


class DownloadWindow:
    def __init__(self):
        self.top = tk.Toplevel()
        self.top.title("Download File")
        self.top.geometry("600x400")
        self.top.configure(bg="#121212")

        tk.Label(self.top, text="DOWNLOAD DOCUMENT", font=("Arial", 18, "bold"), fg="white", bg="#121212").pack(pady=20)
        tk.Label(self.top, text="IPFS Hash", fg="white", bg="#121212").pack()
        self.hash_entry = tk.Entry(self.top, width=50)
        self.hash_entry.pack(pady=5)

        tk.Label(self.top, text="Secret Key", fg="white", bg="#121212").pack()
        self.key_entry = tk.Entry(self.top, width=50, show="*")
        self.key_entry.pack(pady=5)

        tk.Button(
            self.top, text="Download & Decrypt",
            bg="#43a047", fg="white", width=20,
            command=self.download_file
        ).pack(pady=15)

    def download_file(self):
        ipfs_hash = self.hash_entry.get()
        key = self.key_entry.get()
        if not ipfs_hash or not key:
            messagebox.showerror("Error", "All fields required!")
            return

        save_path = filedialog.asksaveasfilename(title="Save File As")
        if not save_path:
            return

        try:
            temp_path = "temp_download.enc"
            messagebox.showinfo("Please Wait", "Downloading from Pinata IPFS...")
            download_from_ipfs(ipfs_hash, temp_path)
            decrypt_file(temp_path, key, save_path)
            os.remove(temp_path)
            messagebox.showinfo("Success", f" File Decrypted and Saved at:\n{save_path}")
        except Exception as e:
            messagebox.showerror("Download Failed", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()
