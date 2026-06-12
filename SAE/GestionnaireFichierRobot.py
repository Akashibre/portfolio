import sys
import subprocess
import csv
import tkinter as tk
from tkinter import filedialog, messagebox
from threading import Thread
import shutil
import datetime
from pathlib import Path
import os
import webbrowser

# Fonction pour installer automatiquement les bibliothèques (non standard de py) nécessaires au fonctionnement du programme
def verifier_installer_modules(fichier_csv):
    try:
        with open(fichier_csv, newline='', encoding='utf-8') as f:
            lignes = list(csv.reader(f, delimiter=';'))
            param_modules = lignes[3][1]
    except Exception as e:
        # Affichage de la boîte de message
        messagebox.showinfo("Information", f"Erreur de lecture du fichier CSV ./datas/fichierparam.csv : {e}")
        # Fermeture de l'application
        sys.exit(1)

    if param_modules == "True":
        return

    modules = ["together", "ttkbootstrap", "pillow"]
    for module in modules:
        try:
            __import__(module)
        except ImportError:
            print(f"{module} n'est pas installé. Tentative d'installation...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", module])
            except Exception as e:
                print(f"Échec de l'installation de {module} : {e}")
                sys.exit(1)

    try:
        lignes[3][1] = 'True'
        with open(fichier_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerows(lignes)
        print("Modules installés avec succès. Paramètre mis à jour.")
    except Exception as e:
        print(f"Erreur de mise à jour du fichier CSV : {e}")

fichier_csv = "./datas/fichierparam.csv"
verifier_installer_modules(fichier_csv)

# Importation des modules après la vérification
try:
    from together import Together
    from PIL import Image, ImageTk, ImageSequence
    import ttkbootstrap as ttk
except ImportError as e:
    messagebox.showinfo("Erreur d'importation", f"Erreur lors de l'importation d'un module : {e}\nSi c'est la première fois que vous ouvrez ce programme sur ce PC, essayez de changer le paramètre param_modules dans le fichier ./datas/fichierparam.csv à False et relancez le programme.")

# Code principal
class RobotFileManager:
    """Classe principale gérant l'application de gestion de fichiers Robot Framework"""

    def load_settings(self):
        """Charge les paramètres depuis le fichier CSV et retourne le thème + dernier fichier."""
        settings_file = Path("datas/fichierparam.csv")
        theme = "cyborg"
        last_file = ""

        if settings_file.exists():
            try:
                with settings_file.open("r", encoding="utf-8") as f:
                    for line in f:
                        parts = line.strip().split(";")
                        if len(parts) == 2:
                            key, value = parts[0].strip().lower(), parts[1].strip()

                            if key == "theme":
                                theme = value
                            elif key == "lien":
                                last_file = value
            except Exception as e:
                messagebox.showinfo("Erreur", f"Erreur lors du chargement des paramètres : {e}")

        return theme, last_file

    def __init__(self, root):
        """Initialise l'interface graphique et les variables d'état"""
        self.root = root
        self.file_path = tk.StringVar()
        self.current_theme, last_file = self.load_settings()  # Charge le thème + dernier fichier
        self.file_path.set(last_file)  # Met à jour self.file_path avec last_file
        self.edit_window = None
        self.documentation_lines = []

        # Configuration initiale de la fenêtre
        self.setup_window()
        self.create_widgets()

        if last_file:
            self.run_button.config(state="normal")
            self.translate_button.config(state="normal")
            self.edit_button.config(state="normal")
            self.logs.config(state="normal")

        # Gestion de la position de la fenêtre
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.after(1, self.root.attributes, "-topmost", False)
        self.root.protocol("WM_DELETE_WINDOW", self.on_main_window_close)
        self.root.iconbitmap("./datas/images/icon.ico")

    def setup_window(self):
        """Configure les paramètres de base de la fenêtre principale"""
        self.root.title("Gestionnaire de fichiers .robot")
        self.root.geometry("1200x600")
        self.root.resizable(False, False)
        self.root.style.theme_use(self.current_theme)

    def create_widgets(self):
        """Crée et positionne tous les éléments de l'interface"""
        self.image_button = tk.Button(self.root, command=self.change_theme, bd=0)
        self.image_button.place(x=10, y=10, width=100, height=100)
        self.update_theme_image(self.current_theme)

        ttk.Label(self.root, text="Gestionnaire de fichiers .robot", font=("Helvetica", 16, "bold")).pack(pady=15)

        ttk.Button(
            self.root,
            text="Sélectionner un fichier .robot",
            command=self.select_file,
            bootstyle="success-outline",
        ).pack(pady=10)

        ttk.Label(self.root, textvariable=self.file_path, wraplength=550, font=("Helvetica", 12)).pack(pady=10)

        self.run_button = ttk.Button(self.root, text="Lancer le fichier", command=self.run_file, bootstyle="primary-outline", state="disabled")
        self.run_button.pack(pady=10)

        self.translate_button = ttk.Button(self.root, text="Traduire le code .robot", command=self.translate_file, bootstyle="success-outline", state="disabled")
        self.translate_button.pack(pady=10)

        self.edit_button = ttk.Button(self.root, text="Modifier le code .robot", command=self.edit_file, bootstyle="warning-outline", state="disabled")
        self.edit_button.pack(pady=10)

        ttk.Button(self.root, text="Quitter", command=self.quit_application, bootstyle="danger-outline").pack(pady=10)

        self.logs = ttk.Button(self.root, text="Logs", command=self.watch_logs, bootstyle="secondary-outline", state="disabled")
        self.logs.place(x=1100, y=20, width=80, height=30)

    def select_file(self):
        """Ouvre un dialogue de sélection de fichier .robot et met à jour le fichier CSV"""
        file_path = filedialog.askopenfilename(filetypes=[("Robot Files", "*.robot")])
        if file_path:
            self.file_path.set(file_path)
            self.run_button.config(state="normal")
            self.translate_button.config(state="normal")
            self.edit_button.config(state="normal")

            # Mettre à jour le fichier CSV avec le nouveau lien
            self.save_last_file(file_path)

    def save_last_file(self, file_path):
        """Met à jour le fichier CSV avec le dernier fichier ouvert"""
        settings_file = Path("datas/fichierparam.csv")
        lines = ["NameParameter;DataParameter\n", "theme;" + self.current_theme + "\n", "lien;" + file_path + "\n", "param_modules;True"]  # param_modules est forcément true si l'utilisateur a accès à l'app

        try:
            with settings_file.open("w", encoding="utf-8") as f:
                f.writelines(lines)
        except Exception as e:
            print(f"Erreur lors de l'enregistrement du fichier : {e}")

    def run_file(self):
        """Exécute le fichier Robot sélectionné"""
        file_path = self.file_path.get()
        if not file_path:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un fichier.")
            return

        try:
            if not Path(file_path).exists():
                messagebox.showerror("Erreur", "Le fichier spécifié n'existe pas")
                return

            robot_cmd = shutil.which('robot')
            if not robot_cmd:
                messagebox.showerror(
                    "Erreur",
                    "Commande 'robot' introuvable. Veuillez installer Robot Framework:\n"
                    "pip install robotframework"
                )
                return

            subprocess.run(["python", "-m", "robot", "--outputdir", "datas/logs", file_path], check=True)
            messagebox.showinfo("Succès", "Fichier lancé avec succès.")

        except subprocess.CalledProcessError as e:
            messagebox.showerror("Erreur d'exécution", f"Erreur lors de l'exécution du test (code {e.returncode})")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue : {str(e)}")

    def translate_file(self):
        """Affiche une fenêtre avec le fichier .robot commenté et expliqué en français"""
        file_path = self.file_path.get()
        if not file_path:
            return

        # Création de la fenêtre de traduction
        self.translate_window = tk.Toplevel(self.root)
        self.translate_window.title("Traduction du fichier " + str(file_path))
        self.translate_window.geometry("1000x400")
        self.translate_window.iconbitmap("./datas/images/icon.ico")
        self.translate_window.resizable(False, False)

        # Chargement et redimensionnement du GIF
        self.loading_gif = self.load_and_resize_gif("./datas/images/loading.gif", size=(80, 80))

        # Label pour afficher le GIF animé
        self.loading_label = tk.Label(self.translate_window)
        self.loading_label.pack(expand=True)

        # Démarrer l'animation du GIF
        self.animate_gif(self.loading_gif, self.loading_label)

        # Création du cadre principal pour la zone de texte et la scrollbar
        self.text_frame = tk.Frame(self.translate_window)
        self.text_frame.pack(expand=True, fill="both", padx=10, pady=10)

        # Zone de texte avec scrollbar
        scrollbar = tk.Scrollbar(self.text_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        self.text_area = tk.Text(
            self.text_frame,
            wrap="word",
            yscrollcommand=scrollbar.set,
            font=("Helvetica", 12),
            bg="white", fg="black"
        )
        self.text_area.pack(expand=True, fill="both", side="left")

        # Lier la scrollbar
        scrollbar.config(command=self.text_area.yview)

        # Synchroniser le défilement
        self.text_area.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.update_scroll)

        # Masquer initialement
        self.text_frame.pack_forget()

        # Démarrer la requête API dans un thread séparé
        Thread(target=self.fetch_commented_content, args=(file_path,), daemon=True).start()

    def update_scroll(self, *args):
        """Synchroniser le défilement du texte et des numéros de ligne"""
        self.text_area.yview(*args)
        self.line_numbers.yview(*args)

    def fetch_commented_content(self, file_path):
        """Récupère le contenu commenté et expliqué via l'API (exécuté dans un thread séparé)"""
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                contenu_robot = file.read()

            # Initialisation du client avec votre clé API
            client = Together(api_key="5af6742dad5004833341d99350500ca5eb02ba48af87b9da802abaebd1a10696")

            # Création de la requête pour commenter et expliquer le code
            response = client.chat.completions.create(
                model="meta-llama/Llama-3.3-70B-Instruct-Turbo",
                messages=[
                    {
                        "role": "user",
                        "content": (
                            "Commente et explique ce fichier .robot en français en respectant strictement ces consignes :\n"
                            "1. Ne modifie PAS les mots-clés techniques (ex: '*** Settings ***', '${variable}', '[Documentation]')\n"
                            "2. Ajoute des commentaires en français pour expliquer chaque section, mot-clé ou étape importante.\n"
                            "3. Rajoute dès qu'il y a un commentaire une ligne entre les 2 (une entrée) de façon à ce que le code soit plus épuré (sauf pr les déclarations de variables tu peux les mettres les unes après les autres).\n"
                            "4. Utilise le symbole # pour les commentaires\n"
                            "5. Aucun texte avant/après le code : je veux juste le fichier .robot commenté et expliqué, prêt à l'emploi.\n\n"
                            f"{contenu_robot}"
                        )
                    }
                ],
            )

            # Récupération de la réponse de l'API
            commented_content = response.choices[0].message.content

            # Mettre à jour l'interface graphique avec le contenu commenté
            self.translate_window.after(0, self.display_commented_content, commented_content)

        except Exception as e:
            error_message = f"Erreur lors de la génération des commentaires : {str(e)}\n si le problème persiste, veuillez contacter quentin.chabot@etu.univ-poitiers.fr"
            self.translate_window.after(0, self.display_commented_content, error_message)

    def load_and_resize_gif(self, path, size):
        """Charge et redimensionne un GIF"""
        gif = Image.open(path)
        frames = []
        for frame in ImageSequence.Iterator(gif):
            frame = frame.resize(size, Image.Resampling.LANCZOS)  # Redimensionnement
            frames.append(ImageTk.PhotoImage(frame))
        return frames

    def animate_gif(self, frames, label, frame_index=0):
        """Anime le GIF en boucle"""
        if frame_index >= len(frames):
            frame_index = 0  # Revenir au début après la dernière frame
        label.config(image=frames[frame_index])
        self.translate_window.after(100, self.animate_gif, frames, label, frame_index + 1)  # 100 ms entre les frames

    def display_commented_content(self, content):
        """Affiche le contenu commenté et masque le GIF de chargement"""
        # Masquer le GIF de chargement
        self.loading_label.pack_forget()

        # Afficher la zone de texte avec le contenu commenté
        self.text_frame.pack(expand=True, fill="both", padx=10, pady=10)

        self.text_area.config(state="normal")
        self.text_area.delete("1.0", "end")
        self.text_area.insert("1.0", content)
        self.text_area.config(state="disabled")

    def edit_file(self):
        """Ouvre une interface pour ajouter du code au fichier Robot Framework"""
        file_path = self.file_path.get()
        if not file_path:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un fichier.")
            return

        self.edit_window = tk.Toplevel(self.root)
        self.edit_window.title("Modifier le code .robot")
        self.edit_window.geometry("800x600")
        self.edit_window.iconbitmap("./datas/images/icon.ico")
        self.edit_window.resizable(False, False)

        # Ajout des boutons pour ajouter du code
        self.button_frame = tk.Frame(self.edit_window)
        self.button_frame.pack(pady=10)

        ttk.Button(self.button_frame, text="Click", command=self.on_click, bootstyle="info").pack(side="left", padx=5)
        self.code_entry = tk.Text(self.button_frame, height=5, width=50, font=("Helvetica", 12))
        self.code_entry.pack(side="left", padx=5)
        ttk.Button(self.button_frame, text="Ajouter", command=self.add_code_to_file, bootstyle="success").pack(side="left", padx=5)

        # Ajout de la zone de texte pour afficher les documentations
        self.documentation_frame = tk.Frame(self.edit_window)
        self.documentation_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.documentation_text = tk.Text(self.documentation_frame, wrap="word", font=("Helvetica", 12), bg="white", fg="black")
        self.documentation_text.pack(expand=True, fill="both")

        # Charger et afficher les documentations
        self.load_documentations(file_path)

    def on_click(self):
        """Ajoute le code pour un clic au fichier sélectionné, le sauvegarde, et met à jour la zone de texte"""
        file_path = self.file_path.get()
        if not file_path:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un fichier.")
            return

        try:
            # Code pour un clic
            click_code = """
*** Test Cases ***
Clic sur un élément
    [Documentation]    Effectue un clic sur un élément
    Click Element    xpath=//*[@id="element_id"]
"""
            # Ajouter le code au fichier
            with open(file_path, "a", encoding="utf-8") as file:
                file.write("\n" + click_code + "\n")

            # Mettre à jour la zone de texte avec le contenu du fichier
            self.load_documentations(file_path)

            messagebox.showinfo("Succès", "Code ajouté et sauvegardé avec succès.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'ajout du code : {e}")

    def add_code_to_file(self):
        """Ajoute le code pour le texte entré par l'utilisateur au fichier, le sauvegarde, et met à jour la zone de texte"""
        file_path = self.file_path.get()
        if not file_path:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un fichier.")
            return

        code_to_add = self.code_entry.get("1.0", "end-1c")
        if not code_to_add.strip():
            messagebox.showwarning("Avertissement", "Veuillez entrer du texte à ajouter.")
            return

        try:
            # Code pour ajouter du texte
            text_code = f"""
*** Test Cases ***
Ajouter du texte
    [Documentation]    Ajouter du texte au fichier
    Log    {code_to_add.strip()}
"""
            # Ajouter le code au fichier
            with open(file_path, "a", encoding="utf-8") as file:
                file.write("\n" + text_code + "\n")

            # Mettre à jour la zone de texte avec le contenu du fichier
            self.load_documentations(file_path)

            messagebox.showinfo("Succès", "Code ajouté et sauvegardé avec succès.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'ajout du code : {e}")

    def save_documentations(self):
        """Sauvegarde les modifications des documentations dans le fichier Robot Framework"""
        file_path = self.file_path.get()
        if not file_path:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un fichier.")
            return

        try:
            with open(file_path, "w", encoding="utf-8") as file:
                file.write(self.documentation_text.get("1.0", "end-1c"))
            messagebox.showinfo("Succès", "Documentations sauvegardées avec succès.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde des documentations : {e}")

    def load_documentations(self, file_path):
        """Charge les documentations du fichier Robot Framework"""
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read()
            # Filtrer uniquement les lignes de documentation
            documentation_lines = [line for line in content.splitlines() if line.strip().startswith("[Documentation]")]
            self.documentation_lines = documentation_lines
            documentation_content = "\n".join(documentation_lines)
            self.documentation_text.delete("1.0", "end")
            self.documentation_text.insert("1.0", documentation_content)

            # Ajouter des boutons de déplacement pour chaque documentation
            for index, line in enumerate(documentation_lines):
                frame = tk.Frame(self.documentation_frame)
                frame.pack(fill="x", padx=5, pady=2)

                label = tk.Label(frame, text=line, anchor="w")
                label.pack(side="left", fill="x", expand=True)

                move_up_button = tk.Button(frame, text="↑", command=lambda i=index: self.move_documentation_up(i))
                move_up_button.pack(side="right")

                move_down_button = tk.Button(frame, text="↓", command=lambda i=index: self.move_documentation_down(i))
                move_down_button.pack(side="right")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement des documentations : {e}")

    def move_documentation_up(self, index):
        """Déplace la documentation vers le haut"""
        if index > 0:
            self.documentation_lines[index], self.documentation_lines[index - 1] = (
                self.documentation_lines[index - 1],
                self.documentation_lines[index],
            )
            self.update_documentation_display()

    def move_documentation_down(self, index):
        """Déplace la documentation vers le bas"""
        if index < len(self.documentation_lines) - 1:
            self.documentation_lines[index], self.documentation_lines[index + 1] = (
                self.documentation_lines[index + 1],
                self.documentation_lines[index],
            )
            self.update_documentation_display()

    def update_documentation_display(self):
        """Met à jour l'affichage des documentations"""
        self.documentation_text.delete("1.0", "end")
        self.documentation_text.insert("1.0", "\n".join(self.documentation_lines))

    def change_theme(self):
        """Change le thème visuel entre clair et sombre"""
        new_theme = "minty" if self.current_theme == "cyborg" else "cyborg"
        self.root.style.theme_use(new_theme)
        self.current_theme = new_theme
        self.update_theme_image(new_theme)
        self.save_settings()

    def update_theme_image(self, theme):
        """Met à jour l'image en fonction du thème sélectionné"""
        try:
            image_file = "./datas/images/robot_framework_black.png" if theme == "minty" else "./datas/images/robot_framework_white.png"
            self.image_top_left = tk.PhotoImage(file=image_file)
            self.image_button.config(image=self.image_top_left, relief="flat", bg=self.root.cget("bg"))
        except Exception as e:
            self.image_button.config(
                text="Robot Framework\n(Changer le thème)",
                font=("Helvetica", 10, "italic"),
                fg="white",
                wraplength=100
            )

    def save_settings(self):
        """Sauvegarde le thème courant dans le fichier CSV."""
        settings_file = Path("datas/fichierparam.csv")
        try:
            with settings_file.open("w", encoding="utf-8") as f:
                f.write(f"NameParameter;DataParameter\n")
                f.write(f"theme;{self.current_theme}\n")
                f.write(f"lien;{self.file_path.get()}\n")
                # Si l'utilisateur a changé le thème, alors param_modules est forcément true (si les modules ne sont pas installés, le programme ne fonctionne pas)
                f.write(f"param_modules;True")
        except Exception as e:
            print(f"Erreur lors de la sauvegarde des paramètres : {e}")

    def on_main_window_close(self):
        if self.edit_window and self.edit_window.winfo_exists():
            messagebox.showwarning("Attention", "Fermez d'abord la fenêtre d'édition !")
        else:
            self.quit_application()

    def quit_application(self):
        self.root.quit()
        self.root.destroy()

    def watch_logs(self):
        """Affiche une fenêtre pour voir les logs et les supprimer"""
        log_window = tk.Toplevel(self.root)
        log_window.title("Logs")
        log_window.geometry("300x200")
        log_window.iconbitmap("./datas/images/icon.ico")
        log_window.resizable(False, False)

        def open_log_file(file_name):
            """Ouvre un fichier log dans le navigateur"""
            log_path = os.path.join("datas/logs", file_name)
            if os.path.exists(log_path):
                webbrowser.open(log_path)
            else:
                messagebox.showerror("Erreur", f"Le fichier {file_name} n'existe pas.")

        def delete_logs():
            """Supprime tous les fichiers logs"""
            if messagebox.askyesno("Confirmation", "Voulez-vous vraiment supprimer tous les logs ?"):
                try:
                    for file_name in ["log.html", "report.html", "output.xml"]:
                        file_path = os.path.join("logs", file_name)
                        if os.path.exists(file_path):
                            os.remove(file_path)
                    messagebox.showinfo("Succès", "Les logs ont été supprimés avec succès.")
                except Exception as e:
                    messagebox.showerror("Erreur", f"Impossible de supprimer les logs : {e}")

        # Création des boutons dans la fenêtre
        ttk.Button(log_window, text="Ouvrir log.html", command=lambda: open_log_file("log.html"), bootstyle="success-outline").pack(pady=5)
        ttk.Button(log_window, text="Ouvrir report.html", command=lambda: open_log_file("report.html"), bootstyle="success-outline").pack(pady=5)
        ttk.Button(log_window, text="Supprimer les logs", command=delete_logs, bootstyle="danger").pack(pady=5)

if __name__ == "__main__":
    root = ttk.Window(themename="cyborg")
    app = RobotFileManager(root)
    root.mainloop()
