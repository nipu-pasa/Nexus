odoo.define('pos_restaurant.SubmitOrderButtonInherit', function(require) {
    'use strict';

    const Registries = require('point_of_sale.Registries');
    const SubmitOrderButton = require('pos_restaurant.SubmitOrderButton');

    const SubmitOrderButtonInherit = (SubmitOrderButton) =>
    class extends SubmitOrderButton {
        setup() {
            super.setup();
            this.clicked = false;
        }

        sleep(milliseconds) {
            const date = Date.now();
            let currentDate = null;
            do {
              currentDate = Date.now();
            } while (currentDate - date < milliseconds);
        }

        //@override
        async _onClick() {
            if (this.env.pos.get_order().partner){
                super._onClick()
                this.sleep(this.env.pos.config.session_timeout * 1000)
                this.env.pos.reset_cashier();
                this.showTempScreen('LoginScreen');
            }else{
                return this.showPopup('ErrorPopup', {

                    'title': this.env._t('Deny Order'),

                    'body': this.env._t("Customer Required"),

                });
            }
        }
    }; 
    Registries.Component.extend(SubmitOrderButton, SubmitOrderButtonInherit);
    return SubmitOrderButton;
});