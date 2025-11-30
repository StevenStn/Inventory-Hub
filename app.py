import streamlit as st
import pandas as pd
import plotly.express as px
import random
from datetime import datetime, timedelta

# 1. Configuration de la page
st.set_page_config(
    page_title="Snowfall",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Thème Plotly
plotly_template = "plotly_dark"

# --- FONCTIONS DE CALCUL & GESTION ---

def get_performance_tier(score):
    """Retourne le palier de performance et le pourcentage de bonus."""
    if score >= 100:
        return "Platine", 0.25
    elif score >= 90:
        return "Or", 0.15
    elif score >= 80:
        return "Argent", 0.10
    elif score >= 70:
        return "Bronze", 0.05
    else:
        return "Aucun", 0.0

def calculate_all_metrics(df):
    """Calcule toutes les métriques pour le DataFrame et retourne une nouvelle copie."""
    df_copy = df.copy()
    df_copy['performance_score'] = (df_copy['tasks_completed'] / 30) * 60 + (df_copy['hours_worked'] / 160) * 40
    df_copy['performance_score'] = df_copy['performance_score'].clip(0, 110) # Plafonne le score

    tiers_data = df_copy['performance_score'].apply(get_performance_tier)
    df_copy['bonus_tier'] = [t[0] for t in tiers_data]
    df_copy['bonus_percentage'] = [t[1] for t in tiers_data]
    
    df_copy['bonus_amount'] = df_copy['base_salary'] * df_copy['bonus_percentage']
    return df_copy

def generate_initial_data():
    """Génère 8 employés fictifs."""
    first_names = ["Alice", "Bob", "Charlie", "David", "Eve", "Frank", "Grace", "Heidi"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]
    departments = ["Développement", "Ventes", "Marketing", "Support", "Développement", "Ventes", "Marketing", "Support"]
    data = []
    for i in range(8):
        data.append({
            "id": i + 1,
            "first_name": first_names[i],
            "last_name": last_names[i],
            "department": departments[i],
            "base_salary": random.randint(35000, 80000),
            "tasks_completed": random.randint(10, 30),
            "hours_worked": random.randint(140, 180),
        })
    df = pd.DataFrame(data)
    return calculate_all_metrics(df)

# --- INITIALISATION DU SESSION STATE ---

if 'employees' not in st.session_state:
    st.session_state.employees = generate_initial_data()

# --- INTERFACE UTILISATEUR ---

# Sidebar
with st.sidebar:
    st.title("❄️ Snowfall")
    page = st.selectbox("Navigation", ["Dashboard", "Gestion des Employés", "Analyse de Performance"])
    
    st.sidebar.markdown("---")
    # Bouton pour réinitialiser les données
    if st.button("Réinitialiser les Données"):
        st.session_state.employees = generate_initial_data()
        st.toast("Données réinitialisées avec succès!", icon="🔄")


# --- PAGES ---

if page == "Dashboard":
    st.title("📊 Dashboard")
    df_dashboard = st.session_state.employees

    # KPIs
    total_employees = len(df_dashboard)
    total_bonuses = df_dashboard['bonus_amount'].sum()
    avg_performance = df_dashboard['performance_score'].mean()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total des Employés", f"{total_employees}")
    with col2:
        st.metric("Primes Totales", f"{total_bonuses:,.0f} €")
    with col3:
        st.metric("Performance Moyenne", f"{avg_performance:.2f} %")

    st.markdown("---")

    # Graphiques
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Performance Moyenne par Département")
        perf_by_dept = df_dashboard.groupby('department')['performance_score'].mean().sort_values()
        fig_bar = px.bar(perf_by_dept, 
                         x=perf_by_dept.values, 
                         y=perf_by_dept.index, 
                         orientation='h', 
                         template=plotly_template,
                         title="Performance par Département",
                         labels={'y': 'Département', 'x': 'Score de Performance Moyen'})
        st.plotly_chart(fig_bar, width='stretch')
        
        st.subheader("Évolution des Performances (Simulée)")
        history = []
        for month in range(6, 0, -1):
            date = datetime.now() - timedelta(days=month*30)
            # Simule une performance fluctuante autour de la moyenne actuelle
            sim_perf = avg_performance * (1 + random.uniform(-0.1, 0.05) - (6-month)*0.01)
            history.append({'Mois': date.strftime("%b"), 'Performance': sim_perf})
        
        df_history = pd.DataFrame(history)
        fig_line = px.line(df_history, x='Mois', y='Performance', template=plotly_template, markers=True)
        st.plotly_chart(fig_line, width='stretch')

    with col2:
        st.subheader("Répartition des Employés par Département")
        dept_counts = df_dashboard['department'].value_counts()
        fig_pie = px.pie(values=dept_counts.values, 
                         names=dept_counts.index, 
                         template=plotly_template,
                         title="Répartition par Département",
                         hole=0.4)
        st.plotly_chart(fig_pie, width='stretch')
        
        st.download_button(
            label="📥 Exporter en CSV",
            data=df_dashboard.to_csv(index=False).encode('utf-8'),
            file_name='snowfall_employees.csv',
            mime='text/csv',
        )


elif page == "Gestion des Employés":
    st.title("👥 Gestion des Employés")

    # Formulaire d'ajout
    with st.expander("Ajouter un nouvel employé"):
        with st.form("add_employee_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                first_name = st.text_input("Prénom", key="add_fn")
                department = st.selectbox("Département", st.session_state.employees['department'].unique(), key="add_dept")
            with col2:
                last_name = st.text_input("Nom", key="add_ln")
                base_salary = st.number_input("Salaire de base", min_value=20000, step=1000, key="add_sal")
            
            submitted = st.form_submit_button("Ajouter l'employé")
            if submitted:
                if first_name and last_name and department and base_salary:
                    new_id = max(st.session_state.employees['id']) + 1 if not st.session_state.employees.empty else 1
                    new_employee_data = {
                        "id": new_id,
                        "first_name": first_name,
                        "last_name": last_name,
                        "department": department,
                        "base_salary": base_salary,
                        "tasks_completed": 15, # Valeur par défaut
                        "hours_worked": 160,    # Valeur par défaut
                    }
                    new_employee_df = pd.DataFrame([new_employee_data])
                    st.session_state.employees = pd.concat([st.session_state.employees, new_employee_df], ignore_index=True)
                    st.session_state.employees = calculate_all_metrics(st.session_state.employees)
                    st.toast(f"Employé {first_name} {last_name} ajouté!", icon="✅")
                else:
                    st.warning("Veuillez remplir tous les champs.", icon="⚠️")

    st.markdown("---")
    st.subheader("Liste des Employés")

    # Utilisation de st.data_editor pour l'édition et la suppression
    edited_df = st.data_editor(
        st.session_state.employees,
        num_rows="dynamic",
        key="employee_editor",
        column_config={
            "id": st.column_config.NumberColumn("ID", disabled=True),
            "first_name": "Prénom",
            "last_name": "Nom",
            "department": "Département",
            "base_salary": st.column_config.NumberColumn("Salaire", format="€ %d"),
            "tasks_completed": st.column_config.NumberColumn("Tâches Finies (max 30)"),
            "hours_worked": st.column_config.NumberColumn("Heures Travaillées (max 160)"),
            "performance_score": st.column_config.ProgressColumn("Performance", format="%.2f %%", min_value=0, max_value=110),
            "bonus_tier": "Palier Bonus",
            "bonus_amount": st.column_config.NumberColumn("Montant Bonus", format="€ %.2f")
        },
        # Cache les colonnes de calcul pur
        hide_index=True,
        column_order=("id", "first_name", "last_name", "department", "tasks_completed", "hours_worked", "performance_score", "bonus_tier", "base_salary", "bonus_amount")
    )

    # Si des changements ont eu lieu dans l'éditeur
    if not edited_df.equals(st.session_state.employees):
        # Recalculer toutes les métriques après édition
        st.session_state.employees = calculate_all_metrics(edited_df)
        st.toast("Modifications enregistrées !", icon="💾")
        st.rerun()


elif page == "Analyse de Performance":
    st.title("🚀 Analyse de Performance Individuelle")
    
    df_perf = st.session_state.employees.copy()
    df_perf['full_name'] = df_perf['first_name'] + " " + df_perf['last_name']
    
    employee_options = df_perf['full_name']
    selected_employee_name = st.selectbox("Sélectionnez un employé", employee_options)

    if selected_employee_name:
        employee_idx = df_perf[df_perf['full_name'] == selected_employee_name].index[0]
        
        st.markdown(f"### Performance de **{selected_employee_name}**")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("Métriques de travail")
            # Sliders pour ajuster les performances
            tasks = st.slider(
                "Tâches réalisées", 
                0, 30, 
                int(df_perf.loc[employee_idx, 'tasks_completed']), 
                key=f"tasks_{employee_idx}"
            )
            hours = st.slider(
                "Heures travaillées", 
                0, 200, 
                int(df_perf.loc[employee_idx, 'hours_worked']), 
                key=f"hours_{employee_idx}"
            )

            # Mettre à jour le DataFrame en session_state
            st.session_state.employees.loc[employee_idx, 'tasks_completed'] = tasks
            st.session_state.employees.loc[employee_idx, 'hours_worked'] = hours
            
            # Recalculer les métriques pour tout le monde
            st.session_state.employees = calculate_all_metrics(st.session_state.employees)
            
            # Récupérer les données mises à jour
            updated_employee = st.session_state.employees.loc[employee_idx]


        with col2:
            st.subheader("Résultats")
            score = updated_employee['performance_score']
            tier, pct = updated_employee['bonus_tier'], updated_employee['bonus_percentage']
            bonus = updated_employee['bonus_amount']
            
            st.metric("Score de Performance", f"{score:.2f} %")
            st.metric("Palier Atteint", f"{tier} ({pct*100:.0f}%)")
            st.metric("Montant de la Prime", f"{bonus:,.2f} €")
            
        with col3:
            st.subheader("Visualisation")
            fig_gauge = px.pie(
                values=[score, 110 - score], 
                names=['', ''], 
                hole=0.7,
                color_discrete_sequence=[px.colors.qualitative.Plotly[0], 'rgba(0,0,0,0)'],
                template=plotly_template
            )
            fig_gauge.update_traces(textinfo='none', showlegend=False)
            fig_gauge.update_layout(
                annotations=[dict(text=f'{score:.1f}%', x=0.5, y=0.5, font_size=20, showarrow=False)],
                title='Jauge de Performance'
            )
            st.plotly_chart(fig_gauge, width='stretch')

        if st.button("Sauvegarder les changements"):
            st.toast(f"Performances de {selected_employee_name} mises à jour!", icon="✔️")
            # Le rerun est implicite avec Streamlit après un clic de bouton
            st.rerun()
