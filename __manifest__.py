{
    'name': 'Veganet Attestation Travail',
    'version': '1.0',
    'summary': 'Gestion des demandes attestation de travail',
    'author': 'Mohamed Cherif',
    'category': 'Human Resources',

    'depends': ['hr', 'mail'],

    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/attestation_views.xml',
        'views/menu.xml',
        'report/attestation_report.xml',
    ],

    'installable': True,
    'application': True,
}
