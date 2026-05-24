import tkinter as tk
from tkinter import ttk, messagebox
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import time
import os
from dotenv import load_dotenv

# Charger les variables d'environnement depuis le fichier .env
load_dotenv()

# Reconstruction de la liste des comptes à partir du fichier masqué
COMPTES_GMAIL = [
    {"email": os.getenv("EMAIL_1"), "password": os.getenv("PASS_1")},
    {"email": os.getenv("EMAIL_2"), "password": os.getenv("PASS_2")},
    {"email": os.getenv("EMAIL_3"), "password": os.getenv("PASS_3")}
]

# Les 3 adresses officielles du support de WhatsApp
DESTINATAIRES_WHATSAPP = [
    "support@whatsapp.com",
    "abuse@://whatsapp.com",
    "privacy@://whatsapp.com"
]

class LoadingWindow(tk.Toplevel):
    """Fenêtre de chargement avec un cercle de vérification rotatif"""
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Vérification...")
        self.geometry("300x180")
        self.configure(bg="#000000")
        self.resizable(False, False)
        
        # Rend la fenêtre modale (bloque la fenêtre principale)
        self.transient(parent)
        self.grab_set()
        
        self.frames = ["┤", "┬", "┐", "─", "┘", "┴", "└", "│"]
        self.current_frame = 0
        
        self.lbl_circle = tk.Label(self, text="│", font=("Courier", 28, "bold"), fg="#00FF00", bg="#000000")
        self.lbl_circle.pack(pady=20)
        
        self.lbl_text = tk.Label(self, text="Envoi simultané...", font=("Courier", 11), fg="#00FF00", bg="#000000")
        self.lbl_text.pack(pady=5)
        
        self.running = True
        self.animate()

    def animate(self):
        if self.running:
            self.lbl_circle.config(text=self.frames[self.current_frame])
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            self.after(80, self.animate)

    def stop(self):
        self.running = False
        self.destroy()

def envoi_unique_smtp(compte, destinataire, subject, body, liste_succes):
    """Exécution des connexions en parallèle via Multi-threading"""
    try:
        if not compte["email"] or not compte["password"]:
            return
            
        msg = MIMEMultipart()
        msg['From'] = compte["email"]
        msg['To'] = destinataire
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        server = smtplib.SMTP('://gmail.com', 587)
        server.starttls()
        server.login(compte["email"], compte["password"])
        server.sendmail(compte["email"], destinataire, msg.as_string())
        server.quit()
        
        liste_succes.append(True)
    except Exception as e:
        print(f"Erreur depuis {compte['email']} vers {destinataire}: {e}")

def processus_envoi_parallele():
    numero = entry_number.get().strip()
    motif = combo_reason.get()
    description = text_desc.get("1.0", tk.END).strip()
    
    if not numero or not description or motif == "Sélectionnez le motif...":
        loading_win.stop()
        messagebox.showwarning("Attention", "Veuillez remplir tous les champs correctement.")
        btn_send.config(text="SEND REPORT", state="normal", bg="#111111", fg="#00FF00")
        return

    sujet_mail = f"Signalement d'urgence : {motif} ({numero})"
    corps_mail = (
        f"Bonjour,\n\n"
        f"Je tiens à signaler le numéro suivant pour des activités de type : {motif}.\n"
        f"Numéro de téléphone : {numero}\n\n"
        f"Description détaillée du problème :\n{description}\n\n"
        f"Cordialement."
    )
    
    threads = []
    partages_reussis = []
    
    # Lancement des 9 e-mails en parallèle (Même seconde)
    for compte in COMPTES_GMAIL:
        for destinataire in DESTINATAIRES_WHATSAPP:
            t = threading.Thread(
                target=envoi_unique_smtp, 
                args=(compte, destinataire, subject_mail, corps_mail, partages_reussis)
            )
            threads.append(t)
            t.start()
            
    for t in threads:
        t.join()
        
    loading_win.stop()

    if len(partages_reussis) > 0:
        btn_send.config(text="EMAIL SEND SUCCESSFULLY  ✅", bg="#00FF00", fg="#000000")
        
        # Réinitialisation de l'interface
        entry_number.delete(0, tk.END)
        text_desc.delete("1.0", tk.END)
        combo_reason.set("Sélectionnez le motif...")
    else:
        btn_send.config(text="SEND REPORT (FAILED)", bg="#FF0000", fg="#FFFFFF", state="normal")

def declencher_action():
    global loading_win
    btn_send.config(text="LOADING... ⏳", state="disabled", bg="#222222", fg="#FFFF00")
    loading_win = LoadingWindow(root)
    threading.Thread(target=processus_envoi_parallele, daemon=True).start()

# ==========================================
# INTERFACE GRAPHIQUE PRINCIPALE
# ==========================================
root = tk.Tk()
root.title("DEV LORD SEIGNEUR XPP - Ultra Support Tool")
root.geometry("500x620")
root.configure(bg="#000000")

# Titre Principal Matrix
lbl_title = tk.Label(root, text="DEV LORD SEIGNEUR XPP", font=("Courier", 20, "bold"), fg="#00FF00", bg="#000000")
lbl_title.pack(pady=25)

# ENTER NUMBER
lbl_num = tk.Label(root, text="ENTER NUMBER CIBLE", font=("Courier", 12, "bold"), fg="#00FF00", bg="#000000")
lbl_num.pack(anchor="w", padx=40, pady=5)
entry_number = tk.Entry(root, font=("Courier", 12), bg="#111111", fg="#00FF00", insertbackground="#00FF00", bd=2, relief="groove")
entry_number.pack(fill="x", padx=40, pady=5)

# DESCRIPTION
lbl_desc = tk.Label(root, text="DESCRIPTION", font=("Courier", 12, "bold"), fg="#00FF00", bg="#000000")
lbl_desc.pack(anchor="w", padx=40, pady=5)
text_desc = tk.Text(root, font=("Courier", 11), height=7, bg="#111111", fg="#00FF00", insertbackground="#00FF00", bd=2, relief="groove")
text_desc.pack(fill="x", padx=40, pady=5)

# SÉLECTIONNEZ LE MOTIF
lbl_reason = tk.Label(root, text="SÉLECTIONNEZ LE MOTIF", font=("Courier", 12, "bold"), fg="#00FF00", bg="#000000")
lbl_reason.pack(anchor="w", padx=40, pady=5)

style = ttk.Style()
style.theme_use('clam')
style.configure("TCombobox", fieldbackground="#111111", background="#00FF00", foreground="#00FF00")

combo_reason = ttk.Combobox(root, font=("Courier", 11), values=["Arnaque", "Scam", "Fraude"], state="readonly")
combo_reason.set("Sélectionnez le motif...")
combo_reason.pack(fill="x", padx=40, pady=5)

lbl_spacer = tk.Label(root, bg="#000000")
lbl_spacer.pack(pady=15)

# BOUTTON D'ACTION
btn_send = tk.Button(root, text="FUCKED NUMBER", font=("Courier", 14, "bold"), bg="#111111", fg="#00FF00", 
                     activebackground="#00FF00", activeforeground="#000000", bd=3, relief="raised", command=declencher_action)
btn_send.pack(fill="x", padx=40, pady=15)

root.mainloop()
