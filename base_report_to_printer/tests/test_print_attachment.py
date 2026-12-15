# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from unittest import mock

from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase


class TestPrintAttachment(TransactionCase):
    def test_empty_attachment_blocks_the_whole_batch(self):
        printer = self.env["printing.printer"].create(
            {"name": "Printer", "system_name": "printer"}
        )
        attachments = self.env["ir.attachment"].create(
            [
                {"name": "full.pdf", "raw": b"%PDF-1.4", "mimetype": "application/pdf"},
                {"name": "empty.pdf", "mimetype": "application/pdf"},
            ]
        )
        wizard = self.env["wizard.print.attachment"].create(
            {
                "printer_id": printer.id,
                "attachment_line_ids": [
                    (0, 0, {"attachment_id": attachment.id})
                    for attachment in attachments
                ],
            }
        )
        with (
            mock.patch.object(type(printer), "print_document") as print_document,
            self.assertRaisesRegex(UserError, "empty.pdf"),
        ):
            wizard.print_attachments()
        print_document.assert_not_called()
