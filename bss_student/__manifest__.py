{ 
    'name': 'BSS Student',
    'version': '1.0',
    'summary': 'Module for managing students, classes, subjects, and attendance in BSS',
    'author': 'CK',
    'depends': ['base', 'contacts',],
    "images": ["data/icon.png"],
    'data': [
        # 보안(접근권한) -> 데이터 -> 뷰 순서로 작성
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/student_sequence.xml",
        "data/attendance_sequence.xml",
        "views/student_views.xml",
        "views/class_views.xml",
        "views/subject_views.xml",
        "views/attendance_views.xml",
        "views/menu_views.xml",
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}