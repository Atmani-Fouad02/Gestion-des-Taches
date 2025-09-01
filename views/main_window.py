import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from models.task import Task, Priority
from database.db_manager import DatabaseManager
from utils.auth import AuthManager
from utils.export import ExportManager
import traceback
import json
import os

class MainWindow:
    def __init__(self, root: tk.Tk, user_id: str):
        self.root = root
        self.user_id = user_id
        self.db = DatabaseManager()
        self.export_manager = ExportManager()
        
        # Variable pour stocker l'ID de la tâche sélectionnée
        self.selected_task_id = None
        
        # Configuration de la fenêtre principale
        self.root.title("Gestionnaire de Tâches")
        self.root.geometry("1200x800")
        
        # Configurer la fenêtre pour qu'elle prenne toute la page
        self.root.state('zoomed')  # Maximiser la fenêtre
        
        # Configurer les poids des lignes et colonnes pour le redimensionnement
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Paramètres utilisateur (valeurs par défaut)
        self.settings = self.load_settings()
        
        # Création des widgets
        self.create_widgets()
        
        # Chargement initial des tâches
        self.load_tasks()
        
        # Configuration des notifications
        self.check_upcoming_tasks()

    def create_widgets(self):
        """Crée tous les widgets de l'interface"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Création du notebook (système d'onglets)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Création des onglets
        self.tasks_tab = ttk.Frame(self.notebook)
        self.dashboard_tab = ttk.Frame(self.notebook)
        
        # Ajout des onglets au notebook
        self.notebook.add(self.tasks_tab, text="Tâches")
        self.notebook.add(self.dashboard_tab, text="Dashboard")
        
        # Création du contenu de l'onglet Tâches
        self.create_tasks_tab()
        
        # Création du contenu de l'onglet Dashboard
        self.create_dashboard_tab()

    def create_tasks_tab(self):
        # Configuration du grid pour l'onglet Tâches
        self.tasks_tab.grid_rowconfigure(2, weight=1)  # La ligne du tableau prend tout l'espace disponible
        self.tasks_tab.grid_columnconfigure(0, weight=3)  # La colonne du formulaire
        self.tasks_tab.grid_columnconfigure(1, weight=7)  # La colonne du tableau
        
        # Styles pour les widgets
        style = ttk.Style()
        style.configure('TFrame', background='#f5f5f5')
        style.configure('TLabelframe', background='#f5f5f5', bordercolor='#ddd', borderwidth=2)
        style.configure('TLabelframe.Label', background='#f5f5f5', foreground='#333', font=('Arial', 11, 'bold'))
        style.configure('TButton', font=('Arial', 10), padding=5)
        style.configure('Treeview', rowheight=25, font=('Arial', 10))
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'))
        
        # Styles spécifiques pour les boutons
        style.configure('Add.TButton', background='#4CAF50', foreground='white')
        style.configure('Edit.TButton', background='#2196F3', foreground='white')
        style.configure('Delete.TButton', background='#F44336', foreground='white')
        style.configure('Export.TButton', background='#FF9800', foreground='white')
        
        # Zone de recherche avec style amélioré
        search_frame = ttk.LabelFrame(self.tasks_tab, text="Recherche", padding="15")
        search_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10, padx=5)
        
        ttk.Label(search_frame, text="Nom:").grid(row=0, column=0, padx=5)
        self.search_name = ttk.Entry(search_frame, width=20)
        self.search_name.grid(row=0, column=1, padx=5)
        
        ttk.Label(search_frame, text="Priorité:").grid(row=0, column=2, padx=5)
        self.search_priority = ttk.Combobox(search_frame, values=[p.value for p in Priority])
        self.search_priority.grid(row=0, column=3, padx=5)
        
        ttk.Button(search_frame, text="Rechercher", command=self.search_tasks).grid(row=0, column=4, padx=5)
        
        # Formulaire d'ajout/modification avec style amélioré
        form_frame = ttk.LabelFrame(self.tasks_tab, text="Tâche", padding="15")
        form_frame.grid(row=1, column=0, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10, padx=5)
        
        # Configurer les poids des lignes pour le redimensionnement du formulaire
        for i in range(6):
            form_frame.grid_rowconfigure(i, weight=1)
        form_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Label(form_frame, text="Nom:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=5, pady=8)
        self.task_name = ttk.Entry(form_frame, width=30, font=('Arial', 10))
        self.task_name.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        ttk.Label(form_frame, text="Description:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, padx=5, pady=8)
        self.task_description = tk.Text(form_frame, width=30, height=5, font=('Arial', 10))
        self.task_description.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        ttk.Label(form_frame, text="Date d'échéance:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, padx=5, pady=8)
        self.task_due_date = ttk.Entry(form_frame, width=30, font=('Arial', 10))
        self.task_due_date.grid(row=2, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        ttk.Label(form_frame, text="Priorité:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, padx=5, pady=8)
        self.task_priority = ttk.Combobox(form_frame, values=[p.value for p in Priority], font=('Arial', 10))
        self.task_priority.grid(row=3, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        ttk.Label(form_frame, text="Catégorie:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky=tk.W, padx=5, pady=8)
        self.task_category = ttk.Entry(form_frame, width=30, font=('Arial', 10))
        self.task_category.grid(row=4, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        # Boutons d'action avec style amélioré
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=15)
        
        ttk.Button(button_frame, text="Ajouter", command=self.add_task, style='Add.TButton', width=15).pack(side=tk.LEFT, padx=8)
        ttk.Button(button_frame, text="Modifier", command=self.update_task, style='Edit.TButton', width=15).pack(side=tk.LEFT, padx=8)
        ttk.Button(button_frame, text="Supprimer", command=self.delete_task, style='Delete.TButton', width=15).pack(side=tk.LEFT, padx=8)
        ttk.Button(button_frame, text="Exporter PDF", command=self.export_tasks, style='Export.TButton', width=15).pack(side=tk.LEFT, padx=8)
        
        # Tableau des tâches avec style amélioré
        table_frame = ttk.LabelFrame(self.tasks_tab, text="Liste des tâches", padding="15")
        table_frame.grid(row=1, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10, padx=5)
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        self.tree = ttk.Treeview(table_frame, columns=("name", "description", "due_date", "priority", "category"),
                                show="headings", style="Treeview")
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configuration des colonnes avec largeurs optimisées
        self.tree.heading("name", text="Nom")
        self.tree.heading("description", text="Description")
        self.tree.heading("due_date", text="Date d'échéance")
        self.tree.heading("priority", text="Priorité")
        self.tree.heading("category", text="Catégorie")
        
        # Définir la largeur des colonnes
        self.tree.column("name", width=150, minwidth=100)
        self.tree.column("description", width=300, minwidth=200)
        self.tree.column("due_date", width=120, minwidth=100)
        self.tree.column("priority", width=100, minwidth=80)
        self.tree.column("category", width=120, minwidth=100)
        
        # Barres de défilement verticale et horizontale
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        scrollbar_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # Événement de sélection
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def create_dashboard_tab(self):
        """Crée le contenu de l'onglet Dashboard"""
        # Configuration du grid pour l'onglet Dashboard
        self.dashboard_tab.grid_columnconfigure(0, weight=1)
        self.dashboard_tab.grid_columnconfigure(1, weight=1)
        self.dashboard_tab.grid_rowconfigure(2, weight=1)  # Pour que la section activité récente prenne l'espace disponible
        
        # Styles pour les éléments du dashboard
        style = ttk.Style()
        style.configure('Dashboard.TLabelframe', background='#f5f5f5', bordercolor='#ddd', borderwidth=2)
        style.configure('Dashboard.TLabelframe.Label', background='#f5f5f5', foreground='#333', font=('Arial', 11, 'bold'))
        style.configure('High.Treeview.Row', background='#ffcccc')
        style.configure('Medium.Treeview.Row', background='#ffffcc')
        style.configure('Low.Treeview.Row', background='#ccffcc')
        style.configure('Late.Treeview.Row', background='#ff9999')
        
        # Section des statistiques
        stats_frame = ttk.LabelFrame(self.dashboard_tab, text="Statistiques générales", padding="15", style='Dashboard.TLabelframe')
        stats_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N), pady=10, padx=10)
        
        # Variables pour les statistiques
        self.total_tasks_var = tk.StringVar(value="0")
        self.high_priority_var = tk.StringVar(value="0")
        self.medium_priority_var = tk.StringVar(value="0")
        self.low_priority_var = tk.StringVar(value="0")
        self.completed_tasks_var = tk.StringVar(value="0")
        self.late_tasks_var = tk.StringVar(value="0")
        
        # Tableau des statistiques
        stats_table = ttk.Treeview(stats_frame, columns=("metric", "value"), show="headings", height=6)
        stats_table.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=8)
        
        # Configuration des colonnes
        stats_table.heading("metric", text="Métrique")
        stats_table.heading("value", text="Valeur")
        
        # Définir la largeur des colonnes
        stats_table.column("metric", width=200, minwidth=150)
        stats_table.column("value", width=100, minwidth=80, anchor=tk.CENTER)
        
        # Ajouter les lignes de statistiques
        stats_table.insert("", tk.END, values=("Nombre total de tâches", "0"))
        stats_table.insert("", tk.END, values=("Tâches priorité haute", "0"))
        stats_table.insert("", tk.END, values=("Tâches priorité moyenne", "0"))
        stats_table.insert("", tk.END, values=("Tâches priorité basse", "0"))
        stats_table.insert("", tk.END, values=("Tâches terminées", "0"))
        stats_table.insert("", tk.END, values=("Tâches en retard", "0"))
        
        # Stocker les identifiants des lignes pour les mettre à jour plus tard
        self.stats_rows = {
            "total": stats_table.get_children()[0],
            "high": stats_table.get_children()[1],
            "medium": stats_table.get_children()[2],
            "low": stats_table.get_children()[3],
            "completed": stats_table.get_children()[4],
            "late": stats_table.get_children()[5]
        }
        
        # Section des notifications (comme dans l'onglet Paramètres)
        notifications_frame = ttk.LabelFrame(self.dashboard_tab, text="Notifications", padding="15", style='Dashboard.TLabelframe')
        notifications_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N), pady=10, padx=10)
        
        # Activer/désactiver les notifications
        self.enable_notifications_dashboard_var = tk.BooleanVar(value=self.settings.get("enable_notifications", True))
        notifications_check = ttk.Checkbutton(notifications_frame, text="Activer les notifications d'échéance", 
                                             variable=self.enable_notifications_dashboard_var,
                                             command=self.sync_notification_settings)
        notifications_check.grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=5, pady=8)
        
        # Jours avant échéance
        ttk.Label(notifications_frame, text="Jours avant échéance pour notifier:", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, padx=5, pady=8)
        self.days_before_due_dashboard_var = tk.StringVar(value=self.settings.get("days_before_due", "3"))
        days_before_due_entry = ttk.Entry(notifications_frame, textvariable=self.days_before_due_dashboard_var, width=5)
        days_before_due_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=8)
        
        # Section des tâches en retard
        late_frame = ttk.LabelFrame(self.dashboard_tab, text="Tâches en retard", padding="15", style='Dashboard.TLabelframe')
        late_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=10, padx=10)
        
        # Tableau des tâches en retard
        self.late_tree = ttk.Treeview(late_frame, columns=("name", "due_date", "priority", "days_late"), show="headings", height=4)
        self.late_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configuration des colonnes
        self.late_tree.heading("name", text="Nom")
        self.late_tree.heading("due_date", text="Date d'échéance")
        self.late_tree.heading("priority", text="Priorité")
        self.late_tree.heading("days_late", text="Jours de retard")
        
        # Définir la largeur des colonnes
        self.late_tree.column("name", width=150, minwidth=100)
        self.late_tree.column("due_date", width=120, minwidth=100)
        self.late_tree.column("priority", width=80, minwidth=80)
        self.late_tree.column("days_late", width=100, minwidth=80, anchor=tk.CENTER)
        
        # Barre de défilement
        late_scrollbar = ttk.Scrollbar(late_frame, orient=tk.VERTICAL, command=self.late_tree.yview)
        late_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.late_tree.configure(yscrollcommand=late_scrollbar.set)
        
        # Section d'exportation automatique (comme dans l'onglet Paramètres)
        export_frame = ttk.LabelFrame(self.dashboard_tab, text="Exportation automatique", padding="15", style='Dashboard.TLabelframe')
        export_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=10, padx=10)
        
        # Activer/désactiver l'exportation automatique
        self.auto_export_dashboard_var = tk.BooleanVar(value=self.settings.get("auto_export", False))
        auto_export_check = ttk.Checkbutton(export_frame, text="Activer l'exportation hebdomadaire en PDF", 
                                           variable=self.auto_export_dashboard_var,
                                           command=self.sync_export_settings)
        auto_export_check.grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=5, pady=8)
        
        # Dossier d'exportation
        ttk.Label(export_frame, text="Dossier d'exportation:", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, padx=5, pady=8)
        self.export_folder_dashboard_var = tk.StringVar(value=self.settings.get("export_folder", "exports"))
        export_folder_entry = ttk.Entry(export_frame, textvariable=self.export_folder_dashboard_var, width=30)
        export_folder_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        browse_button = ttk.Button(export_frame, text="Parcourir...", command=self.browse_export_folder)
        browse_button.grid(row=1, column=2, padx=5, pady=8)
        
        # Section nombre maximal de tâches (comme dans l'onglet Paramètres)
        max_tasks_frame = ttk.LabelFrame(self.dashboard_tab, text="Limites", padding="15", style='Dashboard.TLabelframe')
        max_tasks_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=10, padx=10)
        
        # Nombre maximal de tâches
        ttk.Label(max_tasks_frame, text="Nombre maximal de tâches:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=5, pady=8)
        self.max_tasks_dashboard_var = tk.StringVar(value=self.settings.get("max_tasks", "50"))
        max_tasks_entry = ttk.Entry(max_tasks_frame, textvariable=self.max_tasks_dashboard_var, width=10)
        max_tasks_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=8)
        
        # Section activité récente
        activity_frame = ttk.LabelFrame(self.dashboard_tab, text="Activité récente", padding="15", style='Dashboard.TLabelframe')
        activity_frame.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10, padx=10)
        activity_frame.grid_rowconfigure(0, weight=1)
        activity_frame.grid_columnconfigure(0, weight=1)
        
        # Tableau des activités récentes
        self.activity_tree = ttk.Treeview(activity_frame, columns=("date", "action", "task_name"), show="headings", height=6)
        self.activity_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configuration des colonnes
        self.activity_tree.heading("date", text="Date")
        self.activity_tree.heading("action", text="Action")
        self.activity_tree.heading("task_name", text="Tâche")
        
        # Définir la largeur des colonnes
        self.activity_tree.column("date", width=150, minwidth=120)
        self.activity_tree.column("action", width=100, minwidth=80)
        self.activity_tree.column("task_name", width=300, minwidth=200)
        
        # Barre de défilement
        activity_scrollbar = ttk.Scrollbar(activity_frame, orient=tk.VERTICAL, command=self.activity_tree.yview)
        activity_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.activity_tree.configure(yscrollcommand=activity_scrollbar.set)
        
        # Bouton de rafraîchissement et d'enregistrement
        button_frame = ttk.Frame(self.dashboard_tab)
        button_frame.grid(row=3, column=1, pady=10)
        
        refresh_button = ttk.Button(button_frame, text="Rafraîchir", command=self.update_dashboard)
        refresh_button.pack(side=tk.LEFT, padx=10)
        
        save_dashboard_button = ttk.Button(button_frame, text="Enregistrer les paramètres", command=self.save_settings)
        save_dashboard_button.pack(side=tk.LEFT, padx=10)

    def load_tasks(self):
        """Charge les tâches dans le tableau"""
        # Effacer le tableau
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Récupérer les tâches
        tasks = self.db.get_tasks(self.user_id)
        
        # Palette de couleurs variées pour les tâches
        colors = [
            '#FFD6D6', '#FFE8D6', '#FFFBD6', '#E8FFD6', '#D6FFD6', 
            '#D6FFEC', '#D6FEFF', '#D6ECFF', '#D6D6FF', '#ECD6FF',
            '#FFD6FF', '#FFD6EC', '#FFAAA5', '#A8E6CF', '#DCEDC1',
            '#FFD3B6', '#FFAAA5', '#FF8B94', '#EAFFD0', '#B8F2E6',
            '#AED9E0', '#FFA69E', '#FAF3DD', '#B8F2E6', '#FEF9FF'
        ]
        
        # Afficher les tâches avec des couleurs uniques
        for i, task in enumerate(tasks):
            # Attribuer une couleur unique à chaque tâche
            color_index = i % len(colors)
            color = colors[color_index]
            tag_name = f"task_{i}"
            
            # Insérer la tâche avec son tag unique
            item_id = self.tree.insert("", tk.END, values=(
                task.name,
                task.description,
                task.due_date.strftime("%d/%m/%Y"),
                task.priority.value,
                task.category
            ), tags=(str(task._id), tag_name))
            
            # Configurer le tag avec sa couleur unique
            self.tree.tag_configure(tag_name, background=color)
            
        # Mettre à jour le dashboard
        self.update_dashboard()

    def add_task(self):
        """Ajoute une nouvelle tâche"""
        try:
            # Récupérer les valeurs
            name = self.task_name.get()
            description = self.task_description.get("1.0", tk.END).strip()
            due_date = datetime.strptime(self.task_due_date.get(), "%d/%m/%Y")
            priority = Priority(self.task_priority.get())
            category = self.task_category.get()
            
            # Créer la tâche
            task = Task(
                name=name,
                description=description,
                due_date=due_date,
                priority=priority,
                category=category,
                user_id=self.user_id
            )
            
            # Ajouter à la base de données
            if self.db.add_task(task):
                self.load_tasks()
                self.clear_form()
                messagebox.showinfo("Succès", "Tâche ajoutée avec succès!")
            else:
                messagebox.showerror("Erreur", "Impossible d'ajouter la tâche")
                
        except ValueError as e:
            messagebox.showerror("Erreur", "Format de date invalide. Utilisez JJ/MM/AAAA")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def update_task(self):
        """Met à jour une tâche sélectionnée"""
        if not self.selected_task_id:
            messagebox.showwarning("Attention", "Veuillez sélectionner une tâche à modifier")
            return
            
        try:
            # Récupérer les valeurs
            name = self.task_name.get()
            description = self.task_description.get("1.0", tk.END).strip()
            due_date = datetime.strptime(self.task_due_date.get(), "%d/%m/%Y")
            priority = Priority(self.task_priority.get())
            category = self.task_category.get()
            
            # Créer la tâche mise à jour
            task = Task(
                name=name,
                description=description,
                due_date=due_date,
                priority=priority,
                category=category,
                user_id=self.user_id
            )
            
            # Afficher des informations de débogage
            print(f"Mise à jour de la tâche avec ID: {self.selected_task_id}")
            print(f"Données de la tâche: {task.to_dict()}")
            
            # Mettre à jour dans la base de données
            if self.db.update_task(self.selected_task_id, task):
                self.load_tasks()
                self.clear_form()
                messagebox.showinfo("Succès", "Tâche mise à jour avec succès!")
            else:
                messagebox.showerror("Erreur", "Impossible de mettre à jour la tâche")
                
        except ValueError as e:
            messagebox.showerror("Erreur", "Format de date invalide. Utilisez JJ/MM/AAAA")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def delete_task(self):
        """Supprime une tâche sélectionnée"""
        if not self.selected_task_id:
            messagebox.showwarning("Attention", "Veuillez sélectionner une tâche à supprimer")
            return
            
        if messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer cette tâche?"):
            print(f"Suppression de la tâche avec ID: {self.selected_task_id}")
            
            if self.db.delete_task(self.selected_task_id):
                self.load_tasks()
                self.clear_form()
                messagebox.showinfo("Succès", "Tâche supprimée avec succès!")
            else:
                messagebox.showerror("Erreur", "Impossible de supprimer la tâche")

    def search_tasks(self):
        """Recherche des tâches selon les critères"""
        criteria = {}
        if self.search_name.get():
            criteria["name"] = self.search_name.get()
        if self.search_priority.get():
            criteria["priority"] = self.search_priority.get()
            
        tasks = self.db.search_tasks(self.user_id, criteria)
        
        # Effacer le tableau
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Afficher les résultats
        for task in tasks:
            self.tree.insert("", tk.END, values=(
                task.name,
                task.description,
                task.due_date.strftime("%d/%m/%Y"),
                task.priority.value,
                task.category
            ), tags=(str(task._id),))

    def export_tasks(self):
        """Exporte les tâches en PDF"""
        try:
            tasks = self.db.get_tasks(self.user_id)
            if not tasks:
                messagebox.showwarning("Attention", "Aucune tâche à exporter")
                return
                
            # Demander à l'utilisateur où enregistrer le fichier
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                title="Enregistrer le rapport PDF"
            )
            
            if not filename:  # L'utilisateur a annulé
                return
                
            if self.export_manager.export_to_pdf(tasks, filename):
                messagebox.showinfo("Succès", f"Tâches exportées avec succès dans {filename}!")
            else:
                messagebox.showerror("Erreur", "Impossible d'exporter les tâches")
        except Exception as e:
            error_details = traceback.format_exc()
            print(f"Erreur lors de l'exportation: {e}\n{error_details}")
            messagebox.showerror("Erreur", f"Impossible d'exporter les tâches: {str(e)}")

    def on_select(self, event):
        """Gère la sélection d'une tâche dans le tableau"""
        selected = self.tree.selection()
        if not selected:
            self.selected_task_id = None
            return
            
        # Récupérer l'ID de la tâche à partir des tags
        self.selected_task_id = self.tree.item(selected[0], "tags")[0]
        print(f"Tâche sélectionnée avec ID: {self.selected_task_id}")
            
        # Récupérer les valeurs de la tâche sélectionnée
        values = self.tree.item(selected[0])["values"]
        
        # Remplir le formulaire
        self.task_name.delete(0, tk.END)
        self.task_name.insert(0, values[0])
        
        self.task_description.delete("1.0", tk.END)
        self.task_description.insert("1.0", values[1])
        
        self.task_due_date.delete(0, tk.END)
        self.task_due_date.insert(0, values[2])
        
        self.task_priority.set(values[3])
        
        self.task_category.delete(0, tk.END)
        self.task_category.insert(0, values[4])

    def clear_form(self):
        """Efface le formulaire"""
        self.task_name.delete(0, tk.END)
        self.task_description.delete("1.0", tk.END)
        self.task_due_date.delete(0, tk.END)
        self.task_priority.set("")
        self.task_category.delete(0, tk.END)
        self.selected_task_id = None

    def load_settings(self):
        """Charge les paramètres utilisateur"""
        # Charger les paramètres par défaut
        settings = {
            "theme": "light",
            "font_size": 12,
            "language": "fr"
        }
        
        # Charger les paramètres utilisateur à partir d'un fichier de configuration
        try:
            with open("settings.json", "r") as file:
                user_settings = json.load(file)
                settings.update(user_settings)
        except FileNotFoundError:
            pass
        
        return settings

    def check_upcoming_tasks(self):
        """Vérifie les tâches à échéance proche"""
        tasks = self.db.get_upcoming_tasks(self.user_id)
        if tasks:
            message = "Tâches à échéance proche:\n\n"
            for task in tasks:
                message += f"- {task.name} (Échéance: {task.due_date.strftime('%d/%m/%Y')})\n"
            messagebox.showwarning("Tâches à échéance", message)
        
        # Vérifier à nouveau dans 1 heure
        self.root.after(3600000, self.check_upcoming_tasks)

    def on_closing(self):
        """Gère la fermeture de l'application"""
        self.db.close()
        self.root.destroy()

    def update_dashboard(self):
        """Met à jour les statistiques et les prochaines échéances"""
        # Récupérer les tâches
        tasks = self.db.get_tasks(self.user_id)
        
        # Récupérer les tâches en retard
        late_tasks = self.db.get_late_tasks(self.user_id)
        
        # Récupérer les activités récentes
        recent_activities = self.db.get_recent_activities(self.user_id)
        
        # Mettre à jour les statistiques
        total_tasks = len(tasks)
        high_priority_tasks = len([task for task in tasks if task.priority == Priority.HIGH])
        medium_priority_tasks = len([task for task in tasks if task.priority == Priority.MEDIUM])
        low_priority_tasks = len([task for task in tasks if task.priority == Priority.LOW])
        late_tasks_count = len(late_tasks)
        
        # Pour l'instant, nous n'avons pas d'attribut completed dans la classe Task
        # Nous allons donc considérer qu'aucune tâche n'est terminée pour le moment
        completed_tasks = 0
        
        # Mettre à jour les variables de statistiques
        self.total_tasks_var.set(total_tasks)
        self.high_priority_var.set(high_priority_tasks)
        self.medium_priority_var.set(medium_priority_tasks)
        self.low_priority_var.set(low_priority_tasks)
        self.completed_tasks_var.set(completed_tasks)
        self.late_tasks_var.set(late_tasks_count)
        
        # Mettre à jour les lignes de statistiques dans le tableau
        stats_table = self.dashboard_tab.winfo_children()[0].winfo_children()[0]  # Accéder au tableau des statistiques
        stats_table.item(self.stats_rows["total"], values=("Nombre total de tâches", total_tasks))
        stats_table.item(self.stats_rows["high"], values=("Tâches priorité haute", high_priority_tasks))
        stats_table.item(self.stats_rows["medium"], values=("Tâches priorité moyenne", medium_priority_tasks))
        stats_table.item(self.stats_rows["low"], values=("Tâches priorité basse", low_priority_tasks))
        stats_table.item(self.stats_rows["completed"], values=("Tâches terminées", completed_tasks))
        stats_table.item(self.stats_rows["late"], values=("Tâches en retard", late_tasks_count))
        
        # Mettre à jour les tâches en retard
        for item in self.late_tree.get_children():
            self.late_tree.delete(item)
            
        for task in late_tasks:
            days_late = (datetime.now() - task.due_date).days
            item_id = self.late_tree.insert("", tk.END, values=(
                task.name,
                task.due_date.strftime("%d/%m/%Y"),
                task.priority.value,
                f"{days_late} jour(s)"
            ))
            
            # Appliquer des couleurs selon la priorité (rouge plus foncé pour les tâches en retard)
            self.late_tree.item(item_id, tags=("late",))
                
        # Configurer les tags pour les couleurs
        self.late_tree.tag_configure("late", background="#ff9999")
        
        # Mettre à jour les activités récentes
        for item in self.activity_tree.get_children():
            self.activity_tree.delete(item)
            
        for activity in recent_activities:
            self.activity_tree.insert("", tk.END, values=(
                activity["date"].strftime("%d/%m/%Y %H:%M"),
                activity["action"],
                activity["task_name"]
            ))
        
        # Mettre à jour les paramètres dans le dashboard
        self.enable_notifications_dashboard_var.set(self.settings.get("enable_notifications", True))
        self.days_before_due_dashboard_var.set(self.settings.get("days_before_due", "3"))
        self.auto_export_dashboard_var.set(self.settings.get("auto_export", False))
        self.export_folder_dashboard_var.set(self.settings.get("export_folder", "exports"))
        self.max_tasks_dashboard_var.set(self.settings.get("max_tasks", "50"))

    def browse_export_folder(self):
        """Ouvre un dialogue pour sélectionner le dossier d'exportation"""
        folder = filedialog.askdirectory(title="Sélectionner le dossier d'exportation")
        if folder:
            self.export_folder_dashboard_var.set(folder)
            # Mettre à jour l'objet settings
            self.settings["export_folder"] = folder

    def save_settings(self):
        """Enregistre les paramètres utilisateur"""
        settings = {
            "max_tasks": self.max_tasks_dashboard_var.get(),
            "enable_notifications": self.enable_notifications_dashboard_var.get(),
            "days_before_due": self.days_before_due_dashboard_var.get(),
            "auto_export": self.auto_export_dashboard_var.get(),
            "export_folder": self.export_folder_dashboard_var.get()
        }
        
        # Mettre à jour l'objet settings
        self.settings.update(settings)
        
        # Enregistrer dans le fichier
        with open("settings.json", "w") as file:
            json.dump(settings, file, indent=4)
        
        messagebox.showinfo("Succès", "Paramètres enregistrés avec succès!")

    def reset_settings(self):
        """Réinitialise les paramètres utilisateur"""
        self.max_tasks_dashboard_var.set("50")
        self.enable_notifications_dashboard_var.set(True)
        self.days_before_due_dashboard_var.set("3")
        self.auto_export_dashboard_var.set(False)
        self.export_folder_dashboard_var.set("exports")
        
        # Mettre à jour l'objet settings
        self.settings = {
            "max_tasks": "50",
            "enable_notifications": True,
            "days_before_due": "3",
            "auto_export": False,
            "export_folder": "exports"
        }
        
        messagebox.showinfo("Succès", "Paramètres réinitialisés avec succès!")

    def update_settings_table(self):
        """Met à jour le tableau des paramètres"""
        # Cette méthode n'est plus nécessaire car nous avons supprimé l'onglet Paramètres
        pass
        
    def save_dashboard_settings(self):
        """Enregistre les paramètres du dashboard"""
        # Cette méthode n'est plus nécessaire car nous utilisons save_settings à la place
        pass

    def toggle_notifications(self):
        """Active ou désactive les notifications"""
        if self.enable_notifications_var.get():
            self.enable_notifications_var.set(False)
            self.notifications_status_var.set("Désactivées")
        else:
            self.enable_notifications_var.set(True)
            self.notifications_status_var.set("Activées")

    def toggle_auto_export(self):
        """Active ou désactive l'exportation automatique"""
        if self.auto_export_var.get():
            self.auto_export_var.set(False)
            self.auto_export_status_var.set("Désactivée")
        else:
            self.auto_export_var.set(True)
            self.auto_export_status_var.set("Activée")

    def sync_notification_settings(self):
        """Synchronise les paramètres de notification"""
        # Cette méthode est appelée quand la case à cocher des notifications est modifiée
        # Nous mettons simplement à jour l'objet settings
        self.settings["enable_notifications"] = self.enable_notifications_dashboard_var.get()

    def sync_export_settings(self):
        """Synchronise les paramètres d'exportation"""
        # Cette méthode est appelée quand la case à cocher d'exportation est modifiée
        # Nous mettons simplement à jour l'objet settings
        self.settings["auto_export"] = self.auto_export_dashboard_var.get()
