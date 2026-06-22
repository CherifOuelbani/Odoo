from dateutil.relativedelta import relativedelta

from odoo import _, fields, models
from odoo.exceptions import UserError


class Attestation(models.Model):
    _name = 'veganet.attestation'
    _description = 'Attestation de travail'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(default="New", readonly=True)
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employe',
        required=True,
        default=lambda self: self.env.user.employee_id,
        tracking=True,
    )
    status = fields.Selection([
        ('draft', 'Draft'),
        ('requested', 'Requested'),
        ('validated', 'Validated'),
        ('rejected', 'Rejected'),
    ], default='draft', tracking=True)

    request_date = fields.Datetime(readonly=True)
    validation_date = fields.Datetime(readonly=True)
    validity = fields.Datetime(readonly=True)
    signed = fields.Boolean(default=False, tracking=True)

    def action_request(self):
        for attestation in self:
            attestation.write({
                'status': 'requested',
                'request_date': fields.Datetime.now(),
            })

    def action_validate(self):
        for attestation in self:
            validation_date = fields.Datetime.now()
            attestation.write({
                'status': 'validated',
                'validation_date': validation_date,
                'validity': validation_date + relativedelta(months=3),
                'signed': True,
            })

    def action_reject(self):
        for attestation in self:
            attestation.write({'status': 'rejected'})
            attestation._send_rejection_email()

    def action_print_attestation(self):
        return self.env.ref(
            'veganet_entretien_moahmedcherif.action_report_attestation'
        ).report_action(self)

    def _get_rejection_email_to(self):
        self.ensure_one()
        employee = self.employee_id
        return (
            employee.work_email
            or employee.private_email
            or employee.work_contact_id.email
            or employee.user_id.email
        )

    def _send_rejection_email(self):
        for attestation in self:
            email_to = attestation._get_rejection_email_to()
            if not email_to:
                raise UserError(_(
                    "Aucun email n'est défini pour l'employé %s."
                ) % attestation.employee_id.name)

            self.env['mail.mail'].sudo().create({
                'subject': _("Rejet de votre demande d'attestation"),
                'body_html': '<p>%s</p>' % _('Votre demande a été rejetée'),
                'email_from': (
                    self.env.company.email_formatted
                    or self.env.user.email_formatted
                    or self.env.user.email
                ),
                'email_to': email_to,
                'auto_delete': False,
            }).send(raise_exception=False)
