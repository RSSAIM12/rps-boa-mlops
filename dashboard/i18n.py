# -*- coding: utf-8 -*-
"""
Multingual Support for BOA RPS Dashboard
Supports: French, English, Arabic
"""

TRANSLATIONS = {
    "fr": {
        # Common
        "app_title": "Système Intelligent RPS",
        "app_subtitle": "Accès sécurisé réservé au personnel autorisé",
        "login": "Se connecter",
        "logout": "Déconnexion",
        "username": "Utilisateur",
        "password": "Mot de passe",
        "username_label": "Identifiant",
        "password_label": "Mot de passe",
        "login_button": "Se connecter",
        "invalid_credentials": "Identifiant ou mot de passe incorrect",
        
        # Roles
        "admin_role": "Administrateur Système",
        "hr_role": "Responsable Ressources Humaines",
        
        # Sidebar
        "language": "Langue",
        "dark_mode": "Mode Sombre",
        "light_mode": "Mode Clair",
        "main_menu": "Menu Principal",
        
        # Navigation - HR
        "dashboard": "📊 Tableau de Bord",
        "hierarchical_analysis": "🏢 Analyse Hiérarchique",
        "employees_list": "👥 Liste des Employés",
        "intelligent_assistant": "🤖 Assistant Intelligent",
        
        # Navigation - Admin
        "pipeline_tracking": "🔄 Suivi Pipeline",
        "model_performance": "📈 Performance Modèles",
        "admin_settings": "⚙️ Paramètres & Rôles",
        
        # Dashboard
        "risk_overview": "Vue d'ensemble des Risques",
        "total_employees": "Total Employés",
        "high_risk": "Haut Risque",
        "avg_psy_score": "Score Moyen PSY",
        "alerts_this_month": "Alertes ce mois",
        "risk_distribution": "Distribution par Niveau de Risque",
        "top_departments": "Top Départements à Risque",
        "data_loading_error": "Erreur de chargement des données",
        "ensure_pipeline_executed": "Assurez-vous que le pipeline Airflow a été exécuté au moins une fois.",
        
        # Hierarchy
        "hierarchy_analysis": "Analyse Hiérarchique des Risques",
        "headquarters_vs_network": "Répartition Siège vs Réseau",
        "headquarters": "Siège",
        "network": "Réseau",
        "org_structure": "Structure Organisationnelle (Sunburst)",
        "explore_hierarchy": "Explorez la hiérarchie en cliquant sur les secteurs. La couleur indique l'intensité du risque (score PSY moyen).",
        "risk_evolution": "Évolution du Risque par Entité",
        "select_entity": "Sélectionner une Région/Pôle pour voir l'évolution :",
        "trend_label": "Tendance du Risque",
        "entity_details": "Détails par Entité",
        
        # Employees
        "at_risk_employees": "Gestion des Employés à Risque",
        "search_filters": "🔍 Filtres de Recherche",
        "search_placeholder": "Nom, Prénom ou Matricule",
        "risk_level": "Niveau de Risque",
        "region_pole": "Pôle / Région",
        "all": "Tous",
        "matching_employees": "employés correspondent à vos critères.",
        "employee_details": "Voir les détails de l'employé :",
        "select": "Sélectionner...",
        "professional_info": "Infos Professionnelles",
        "personal_info": "Infos Personnelles",
        "risk_analysis": "Analyse du Risque",
        "employee_profile": "Profil",
        "position": "Poste",
        "structure": "Structure",
        "gender": "Genre",
        "status": "Situation",
        "children": "Enfants",
        "education": "Études",
        "psychosocial_score": "Score Psychosocial",
        "identified_cause": "Cause identifiée",
        "analysis_ongoing": "Analyse multifactorielle en cours...",
        
        # Assistant
        "intelligent_assistant": "Assistant Intelligent BOA",
        "assistant_description": "Posez vos questions sur la situation psychosociale de la banque. Je suis là pour vous aider à interpréter les données.",
        "hello_message": "Bonjour ! Je suis votre assistant RPS. Comment puis-je vous aider aujourd'hui ?",
        "your_question": "Votre question...",
        "employees_count_response": "Il y a actuellement {} employés suivis dans le système.",
        "high_risk_response": "Nous avons détecté {} employés en situation de risque élevé ou critique.",
        "top_department_response": "Le département le plus représenté dans les suivis est {}.",
        "general_response": "D'après les données actuelles, la tendance globale montre une stabilité du score moyen à {:.2f}. Souhaitez-vous voir le détail d'un pôle spécifique ?",
        
        # Admin
        "pipeline_status": "Suivi Pipeline",
        "model_tracking": "Suivi des Modèles",
        "admin_config": "Paramètres & Rôles",
    },
    
    "en": {
        # Common
        "app_title": "Intelligent RPS System",
        "app_subtitle": "Secure access reserved for authorized personnel",
        "login": "Login",
        "logout": "Logout",
        "username": "User",
        "password": "Password",
        "username_label": "Username",
        "password_label": "Password",
        "login_button": "Sign In",
        "invalid_credentials": "Invalid username or password",
        
        # Roles
        "admin_role": "System Administrator",
        "hr_role": "Human Resources Manager",
        
        # Sidebar
        "language": "Language",
        "dark_mode": "Dark Mode",
        "light_mode": "Light Mode",
        "main_menu": "Main Menu",
        
        # Navigation - HR
        "dashboard": "📊 Dashboard",
        "hierarchical_analysis": "🏢 Hierarchical Analysis",
        "employees_list": "👥 Employee List",
        "intelligent_assistant": "🤖 Intelligent Assistant",
        
        # Navigation - Admin
        "pipeline_tracking": "🔄 Pipeline Tracking",
        "model_performance": "📈 Model Performance",
        "admin_settings": "⚙️ Settings & Roles",
        
        # Dashboard
        "risk_overview": "Risk Overview",
        "total_employees": "Total Employees",
        "high_risk": "High Risk",
        "avg_psy_score": "Average PSY Score",
        "alerts_this_month": "Alerts This Month",
        "risk_distribution": "Risk Level Distribution",
        "top_departments": "Top At-Risk Departments",
        "data_loading_error": "Error loading data",
        "ensure_pipeline_executed": "Make sure the Airflow pipeline has been executed at least once.",
        
        # Hierarchy
        "hierarchy_analysis": "Risk Hierarchical Analysis",
        "headquarters_vs_network": "Headquarters vs Network Distribution",
        "headquarters": "Headquarters",
        "network": "Network",
        "org_structure": "Organizational Structure (Sunburst)",
        "explore_hierarchy": "Explore the hierarchy by clicking on sectors. Color indicates risk intensity (average PSY score).",
        "risk_evolution": "Risk Evolution by Entity",
        "select_entity": "Select a Region/Pole to view evolution:",
        "trend_label": "Risk Trend",
        "entity_details": "Details by Entity",
        
        # Employees
        "at_risk_employees": "Management of At-Risk Employees",
        "search_filters": "🔍 Search Filters",
        "search_placeholder": "Name or Employee ID",
        "risk_level": "Risk Level",
        "region_pole": "Region / Pole",
        "all": "All",
        "matching_employees": "employees match your criteria.",
        "employee_details": "View employee details:",
        "select": "Select...",
        "professional_info": "Professional Information",
        "personal_info": "Personal Information",
        "risk_analysis": "Risk Analysis",
        "employee_profile": "Profile",
        "position": "Position",
        "structure": "Structure",
        "gender": "Gender",
        "status": "Status",
        "children": "Children",
        "education": "Education",
        "psychosocial_score": "Psychosocial Score",
        "identified_cause": "Identified Cause",
        "analysis_ongoing": "Multi-factorial analysis in progress...",
        
        # Assistant
        "intelligent_assistant": "BOA Intelligent Assistant",
        "assistant_description": "Ask questions about the bank's psychosocial situation. I'm here to help you interpret the data.",
        "hello_message": "Hello! I'm your RPS assistant. How can I help you today?",
        "your_question": "Your question...",
        "employees_count_response": "There are currently {} employees being monitored in the system.",
        "high_risk_response": "We have detected {} employees in high or critical risk situations.",
        "top_department_response": "The most represented department in the monitoring is {}.",
        "general_response": "According to current data, the overall trend shows stability in the average score at {:.2f}. Would you like to see details for a specific pole?",
        
        # Admin
        "pipeline_status": "Pipeline Status",
        "model_tracking": "Model Tracking",
        "admin_config": "Settings & Roles",
    },
    
    "ar": {
        # Common
        "app_title": "نظام RPS الذكي",
        "app_subtitle": "الوصول الآمن مخصص للموظفين المصرح لهم",
        "login": "تسجيل الدخول",
        "logout": "تسجيل الخروج",
        "username": "مستخدم",
        "password": "كلمة المرور",
        "username_label": "اسم المستخدم",
        "password_label": "كلمة المرور",
        "login_button": "تسجيل الدخول",
        "invalid_credentials": "اسم مستخدم أو كلمة مرور غير صحيحة",
        
        # Roles
        "admin_role": "مسؤول النظام",
        "hr_role": "مسؤول الموارد البشرية",
        
        # Sidebar
        "language": "اللغة",
        "dark_mode": "الوضع الداكن",
        "light_mode": "الوضع الفاتح",
        "main_menu": "القائمة الرئيسية",
        
        # Navigation - HR
        "dashboard": "📊 لوحة المعلومات",
        "hierarchical_analysis": "🏢 التحليل الهرمي",
        "employees_list": "👥 قائمة الموظفين",
        "intelligent_assistant": "🤖 المساعد الذكي",
        
        # Navigation - Admin
        "pipeline_tracking": "🔄 تتبع خط الأنابيب",
        "model_performance": "📈 أداء النموذج",
        "admin_settings": "⚙️ الإعدادات والأدوار",
        
        # Dashboard
        "risk_overview": "نظرة عامة على المخاطر",
        "total_employees": "إجمالي الموظفين",
        "high_risk": "مخاطر عالية",
        "avg_psy_score": "متوسط درجة PSY",
        "alerts_this_month": "التنبيهات هذا الشهر",
        "risk_distribution": "توزيع مستويات المخاطر",
        "top_departments": "أهم الأقسام المعرضة للخطر",
        "data_loading_error": "خطأ في تحميل البيانات",
        "ensure_pipeline_executed": "تأكد من تنفيذ خط أنابيب Airflow مرة واحدة على الأقل.",
        
        # Hierarchy
        "hierarchy_analysis": "التحليل الهرمي للمخاطر",
        "headquarters_vs_network": "توزيع المقر مقابل الشبكة",
        "headquarters": "المقر",
        "network": "الشبكة",
        "org_structure": "الهيكل التنظيمي (Sunburst)",
        "explore_hierarchy": "استكشف الهرمية بالنقر على القطاعات. يشير اللون إلى شدة المخاطر (متوسط درجة PSY).",
        "risk_evolution": "تطور المخاطر حسب الكيان",
        "select_entity": "حدد منطقة / قطب لعرض التطور:",
        "trend_label": "اتجاه المخاطر",
        "entity_details": "التفاصيل حسب الكيان",
        
        # Employees
        "at_risk_employees": "إدارة الموظفين المعرضين للخطر",
        "search_filters": "🔍 مرشحات البحث",
        "search_placeholder": "الاسم أو معرف الموظف",
        "risk_level": "مستوى المخاطر",
        "region_pole": "المنطقة / القطب",
        "all": "الكل",
        "matching_employees": "موظفون يطابقون معاييرك.",
        "employee_details": "عرض تفاصيل الموظف:",
        "select": "اختر...",
        "professional_info": "المعلومات المهنية",
        "personal_info": "البيانات الشخصية",
        "risk_analysis": "تحليل المخاطر",
        "employee_profile": "الملف الشخصي",
        "position": "المنصب",
        "structure": "الهيكل",
        "gender": "الجنس",
        "status": "الحالة",
        "children": "الأطفال",
        "education": "التعليم",
        "psychosocial_score": "درجة الحالة النفسية الاجتماعية",
        "identified_cause": "السبب المحدد",
        "analysis_ongoing": "التحليل المتعدد العوامل جارٍ...",
        
        # Assistant
        "intelligent_assistant": "مساعد بنك أفريقيا الذكي",
        "assistant_description": "اطرح أسئلة حول الوضع النفسي الاجتماعي للبنك. أنا هنا لمساعدتك على تفسير البيانات.",
        "hello_message": "مرحبا! أنا مساعدك في RPS. كيف يمكنني مساعدتك اليوم؟",
        "your_question": "سؤالك...",
        "employees_count_response": "يوجد حالياً {} موظف يتم مراقبتهم في النظام.",
        "high_risk_response": "لقد اكتشفنا {} موظفين في حالات مخاطر عالية أو حرجة.",
        "top_department_response": "القسم الأكثر تمثيلاً في المراقبة هو {}.",
        "general_response": "وفقاً للبيانات الحالية، يظهر الاتجاه العام استقراراً في متوسط الدرجة عند {:.2f}. هل تود رؤية التفاصيل لقطب معين؟",
        
        # Admin
        "pipeline_status": "حالة خط الأنابيب",
        "model_tracking": "تتبع النموذج",
        "admin_config": "الإعدادات والأدوار",
    }
}

def get_locale(language_code: str) -> dict:
    """Get translations for a specific language"""
    return TRANSLATIONS.get(language_code, TRANSLATIONS["fr"])

def translate(language_code: str, key: str, *args, **kwargs) -> str:
    """Translate a key to the specified language"""
    translations = get_locale(language_code)
    text = translations.get(key, key)
    
    # Handle string formatting if args or kwargs provided
    if args or kwargs:
        try:
            return text.format(*args, **kwargs)
        except (IndexError, KeyError):
            return text
    return text
