import ttkbootstrap as ttk
from views.components.login_window import LoginWindow

def main():
    # Créer la fenêtre principale avec le thème Bootstrap
    root = ttk.Window(
        title="Gestionnaire de Tâches",
        themename="cosmo",  # Thème moderne type Bootstrap
        size=(450, 600),    # Taille de la fenêtre
        resizable=(False, False)  # Empêcher le redimensionnement
    )
    # Centrer la fenêtre sur l'écran
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - 450) // 2
    y = (screen_height - 600) // 2
    root.geometry(f"450x600+{x}+{y}")
    
    # Créer et afficher la fenêtre de connexion
    app = LoginWindow(root)
    
    # Lancer la boucle principale
    root.mainloop()

if __name__ == "__main__":
    main()

def main():
    # Créer la fenêtre principale avec le thème Bootstrap
    root = ttk.Window(
        title="Gestionnaire de Tâches",
        themename="cosmo",  # Thème moderne type Bootstrap
        size=(450, 600),    # Taille de la fenêtre
        resizable=(False, False)  # Empêcher le redimensionnement
    )
    # Centrer la fenêtre sur l'écran
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - 450) // 2
    y = (screen_height - 600) // 2
    root.geometry(f"450x600+{x}+{y}")
    
    # Créer et afficher la fenêtre de connexion
    app = LoginWindow(root)
    
    # Lancer la boucle principale
    root.mainloop()

if __name__ == "__main__":
    main()