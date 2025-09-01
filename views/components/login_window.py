import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from utils.auth import AuthManager
from views.main_window import MainWindow
import json

class LoginWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.auth_manager = AuthManager()
        
        # Configuration de la fenêtre avec le thème Bootstrap
        self.root.title("Connexion - Gestionnaire de Tâches")
        self.style = ttk.Style(theme="cosmo")  # Thème moderne type Bootstrap
        self.root.geometry("450x600")  # Augmentation légère de la taille
        self.root.resizable(False, False)
        
        # Configurer le grid
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Création des widgets
        self.create_widgets()

    def create_widgets(self):
        """Crée tous les widgets de l'interface de connexion"""
        # Frame principal avec padding
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.grid(row=0, column=0, sticky="nsew")
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Bouton de basculement du thème
        theme_button = ttk.Button(
            main_frame,
            text="🌙",
            command=self.toggle_theme,
            bootstyle="link-primary",
            width=3
        )
        theme_button.grid(row=0, column=0, sticky="ne")
        
        # Titre avec style Bootstrap
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, pady=20, sticky="ew")
        title_frame.grid_columnconfigure(0, weight=1)
        
        title_label = ttk.Label(
            title_frame,
            text="Gestionnaire de Tâches",
            font=("Helvetica", 24),
            bootstyle="primary"
        )
        title_label.grid(row=0, column=0)
        
        # Frame de connexion avec style Bootstrap
        login_frame = ttk.Frame(main_frame, bootstyle="default")
        login_frame.grid(row=1, column=0, pady=10, sticky="ew")
        login_frame.grid_columnconfigure(1, weight=1)
        
        # Titre de la section connexion
        ttk.Label(
            login_frame,
            text="Connexion",
            font=("Helvetica", 16),
            bootstyle="primary"
        ).grid(row=0, column=0, columnspan=2, pady=10)
        
        # Formulaire de connexion
        ttk.Label(login_frame, text="Nom d'utilisateur:", bootstyle="secondary").grid(
            row=1, column=0, sticky="w", pady=5
        )
        self.username = ttk.Entry(login_frame, width=30)
        self.username.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        
        ttk.Label(login_frame, text="Mot de passe:", bootstyle="secondary").grid(
            row=2, column=0, sticky="w", pady=5
        )
        self.password = ttk.Entry(login_frame, width=30, show="•")
        self.password.grid(row=2, column=1, sticky="ew", padx=5, pady=5)
        
        # Boutons de connexion
        button_frame = ttk.Frame(login_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=15)
        
        ttk.Button(
            button_frame,
            text="Connexion",
            command=self.login,
            bootstyle="primary",
            width=15
        ).pack(side="left", padx=5)
        
        ttk.Button(
            button_frame,
            text="Inscription",
            command=self.show_register,
            bootstyle="secondary outline",
            width=15
        ).pack(side="left", padx=5)
        
        # Frame d'inscription
        self.register_frame = ttk.Frame(main_frame, bootstyle="default")
        self.register_frame.grid(row=2, column=0, pady=10, sticky="ew")
        self.register_frame.grid_columnconfigure(1, weight=1)
        
        # Titre de la section inscription
        ttk.Label(
            self.register_frame,
            text="Créer un compte",
            font=("Helvetica", 16),
            bootstyle="primary"
        ).grid(row=0, column=0, columnspan=2, pady=10)
        
        # Formulaire d'inscription
        ttk.Label(self.register_frame, text="Nom d'utilisateur:", bootstyle="secondary").grid(
            row=1, column=0, sticky="w", pady=5
        )
        self.reg_username = ttk.Entry(self.register_frame, width=30)
        self.reg_username.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.register_frame, text="Mot de passe:", bootstyle="secondary").grid(
            row=2, column=0, sticky="w", pady=5
        )
        self.reg_password = ttk.Entry(self.register_frame, width=30, show="•")
        self.reg_password.grid(row=2, column=1, sticky="ew", padx=5, pady=5)
        
        ttk.Label(self.register_frame, text="Confirmer le mot de passe:", bootstyle="secondary").grid(
            row=3, column=0, sticky="w", pady=5
        )
        self.reg_confirm_password = ttk.Entry(self.register_frame, width=30, show="•")
        self.reg_confirm_password.grid(row=3, column=1, sticky="ew", padx=5, pady=5)
        
        # Boutons d'inscription
        reg_button_frame = ttk.Frame(self.register_frame)
        reg_button_frame.grid(row=4, column=0, columnspan=2, pady=15)
        
        ttk.Button(
            reg_button_frame,
            text="S'inscrire",
            command=self.register,
            bootstyle="success",
            width=15
        ).pack(side="left", padx=5)
        
        ttk.Button(
            reg_button_frame,
            text="Annuler",
            command=self.hide_register,
            bootstyle="danger outline",
            width=15
        ).pack(side="left", padx=5)
        
        # Cacher le formulaire d'inscription par défaut
        self.register_frame.grid_remove()

    def login(self):
        """Gère la connexion de l'utilisateur"""
        username = self.username.get().strip()
        password = self.password.get()
        
        # Validation des champs
        if not username:
            messagebox.showerror("Erreur", "Veuillez entrer un nom d'utilisateur")
            self.username.focus()
            return
            
        if not password:
            messagebox.showerror("Erreur", "Veuillez entrer un mot de passe")
            self.password.focus()
            return
        
        # Afficher un indicateur de chargement
        login_status = ttk.Label(
            self.root,
            text="Connexion en cours...",
            bootstyle="info"
        )
        login_status.place(relx=0.5, rely=0.4, anchor="center")
        self.root.update()  # Forcer la mise à jour de l'interface
        
        # Tentative de connexion
        result = self.auth_manager.login(username, password)
        
        # Supprimer l'indicateur de chargement
        login_status.destroy()
        
        if result.success:
            self.open_main_window(result.data)
        else:
            messagebox.showerror(
                "Erreur de connexion",
                result.message
            )
            self.password.delete(0, tk.END)
            self.password.focus()

    def register(self):
        """Gère l'inscription d'un nouvel utilisateur"""
        # Récupérer les valeurs des champs
        username = self.reg_username.get().strip()
        password = self.reg_password.get()
        confirm_password = self.reg_confirm_password.get()
        
        # Validation des mots de passe correspondants
        if password != confirm_password:
            messagebox.showerror("Erreur", "Les mots de passe ne correspondent pas")
            self.reg_password.delete(0, tk.END)
            self.reg_confirm_password.delete(0, tk.END)
            self.reg_password.focus()
            return
        
        # Désactiver les champs pendant l'inscription
        self.reg_username.config(state="disabled")
        self.reg_password.config(state="disabled")
        self.reg_confirm_password.config(state="disabled")
        
        # Créer un label de statut pour informer l'utilisateur
        status_label = ttk.Label(
            self.register_frame,
            text="Inscription en cours...",
            bootstyle="info"
        )
        status_label.grid(row=5, column=0, columnspan=2, pady=5)
        self.root.update()  # Forcer la mise à jour de l'interface
        
        try:
            # Procéder à l'inscription via l'AuthManager
            result = self.auth_manager.register(username, password)
            
            # Supprimer le label de statut
            status_label.destroy()
            
            if result.success:
                messagebox.showinfo("Succès", "Inscription réussie! Vous pouvez maintenant vous connecter.")
                self.hide_register()
                self.username.delete(0, tk.END)
                self.password.delete(0, tk.END)
                self.username.insert(0, username)  # Pré-remplir le nom d'utilisateur
                self.password.focus()
            else:
                # Vérifier si c'est une erreur de nom d'utilisateur existant
                if "existe déjà" in result.message:
                    # Afficher le message d'erreur directement dans le formulaire
                    self.error_label = ttk.Label(
                        self.register_frame,
                        text="Ce nom d'utilisateur existe déjà.\nVeuillez en choisir un autre.",
                        bootstyle="danger",
                        justify="center"
                    )
                    self.error_label.grid(row=4, column=0, columnspan=2, pady=5)
                    self.root.after(5000, lambda: self.error_label.destroy() if hasattr(self, 'error_label') else None)
                else:
                    # Afficher le message d'erreur standard
                    messagebox.showerror("Erreur d'inscription", result.message)
                
                # Réactiver les champs en cas d'échec
                self.reg_username.config(state="normal")
                self.reg_password.config(state="normal")
                self.reg_confirm_password.config(state="normal")
                self.reg_username.focus()
                
        except Exception as e:
            status_label.destroy()  # Supprimer le label de statut
            messagebox.showerror("Erreur", f"Une erreur inattendue est survenue:\n{str(e)}")
            # Réactiver les champs
            self.reg_username.config(state="normal")
            self.reg_password.config(state="normal")
            self.reg_confirm_password.config(state="normal")
            self.reg_username.focus()

    def show_register(self):
        """Affiche le formulaire d'inscription"""
        self.register_frame.grid()
        self.reg_username.focus()

    def hide_register(self):
        """Cache le formulaire d'inscription et réinitialise les champs"""
        self.register_frame.grid_remove()
        
        # Réactiver les champs
        self.reg_username.config(state="normal")
        self.reg_password.config(state="normal")
        self.reg_confirm_password.config(state="normal")
        
        # Effacer les champs
        self.reg_username.delete(0, tk.END)
        self.reg_password.delete(0, tk.END)
        self.reg_confirm_password.delete(0, tk.END)

    def open_main_window(self, user_id: str):
        """Ouvre la fenêtre principale de l'application"""
        main_window = ttk.Window(self.root)
        app = MainWindow(main_window, user_id)
        
        # Configurer la fermeture
        main_window.protocol("WM_DELETE_WINDOW", app.on_closing)
        
        # Cacher la fenêtre de connexion
        self.root.withdraw()
        
        # Gérer la fermeture de la fenêtre principale
        def on_main_window_closing():
            app.on_closing()
            self.root.deiconify()
            self.root.destroy()
            
        main_window.protocol("WM_DELETE_WINDOW", on_main_window_closing)

    def toggle_theme(self):
        """Bascule entre le thème clair et sombre"""
        current_theme = self.style.theme_use()
        new_theme = "darkly" if current_theme == "cosmo" else "cosmo"
        self.style.theme_use(new_theme)
        
        # Mettre à jour l'icône du bouton
        theme_button = self.root.winfo_children()[0].winfo_children()[0]
        theme_button.configure(text="☀️" if new_theme == "darkly" else "🌙")
        
        # Sauvegarder le thème dans les paramètres
        try:
            with open('settings.json', 'r') as f:
                settings = json.load(f)
        except FileNotFoundError:
            settings = {}
        
        settings["theme"] = new_theme
        
        try:
            with open('settings.json', 'w') as f:
                json.dump(settings, f)
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de sauvegarder les paramètres: {str(e)}")