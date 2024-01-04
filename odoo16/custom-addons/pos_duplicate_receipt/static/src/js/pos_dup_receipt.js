// This module open source
// Design and development by: TL Technology (thanhchatvn@gmail.com)
odoo.define('pos_duplicate_receipt.DuplicateReceipt', function (require) {
    const ReceiptScreen = require('point_of_sale.ReceiptScreen');
    const Registries = require('point_of_sale.Registries');
    var core = require('web.core');
    var qweb = core.qweb;

    const DuplicateReceipt = (ReceiptScreen) =>
		class extends ReceiptScreen {
			setup() {
            	super.setup();
			}

            async printReceipt() {
                const currentOrder = this.currentOrder;
                const isPrinted = await this._printReceipt();
                if (isPrinted) {
                    currentOrder._printed = true;
                }
            }
    };
    Registries.Component.extend(ReceiptScreen, DuplicateReceipt);
	return ReceiptScreen;  
});
