odoo.define('point_of_sale.ClosePosPopupInherit', function(require) {
    'use strict';

    const Registries = require('point_of_sale.Registries');
    const ClosePosPopup = require('point_of_sale.ClosePosPopup');


    const ClosePosPopupInherit = (ClosePosPopup) =>
		class extends ClosePosPopup {
            setup() {
                super.setup();
            }
            //@override
            async confirm() {
                if (this.hasDifference()){
                    return this.showPopup('ErrorPopup', {

                        'title': this.env._t('Deny Order'),

                        'body': this.env._t("Payments difference can't be accepted."),

                    });
                }else{
                    super.confirm()
                }
            }
        }; 
    Registries.Component.extend(ClosePosPopup, ClosePosPopupInherit);
    return ClosePosPopup;
});
