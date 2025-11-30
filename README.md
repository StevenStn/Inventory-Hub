# Snowfall - Application de Gestion du Personnel

Cette application est un tableau de bord interactif pour la gestion des employés, de leurs performances et de leurs primes, entièrement construit en Python avec Streamlit.

## 🚀 Installation

1.  **Clonez le dépôt ou téléchargez les fichiers.**

2.  **Créez un environnement virtuel Python :**
    ```bash
    python -m venv venv
    ```

3.  **Activez l'environnement virtuel :**
    -   Sur Windows :
        ```bash
        venv\Scripts\activate
        ```
    -   Sur macOS/Linux :
        ```bash
        source venv/bin/activate
        ```

4.  **Installez les dépendances requises :**
    ```bash
    pip install -r requirements.txt
    ```

## ▶️ Lancement de l'application

Une fois les dépendances installées, lancez l'application avec la commande suivante :

```bash
streamlit run app.py
```

L'application devrait s'ouvrir automatiquement dans votre navigateur à l'adresse `http://localhost:8501`.

## ✨ Fonctionnalités

-   **Dashboard** : Visualisez les indicateurs de performance clés (KPIs) et les graphiques dynamiques sur la répartition et la performance des employés.
-   **Gestion des Employés** : Ajoutez, modifiez et supprimez des employés. Les données sont conservées pendant la session.
-   **Analyse des Performances** : Ajustez les métriques de performance d'un employé et voyez l'impact en temps réel sur son score et sa prime.
-   **Exports** : Téléchargez la liste complète des employés au format CSV.
