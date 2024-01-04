// PartnerCreditLimit
odoo.define('member_credit_limit.PartnerCreditLimit', function(require) {
	"use strict";

	const Registries = require('point_of_sale.Registries');
	const ProductScreen = require('point_of_sale.ProductScreen');

	const PartnerCreditLimit = (ProductScreen) =>
		class extends ProductScreen {
			setup() {
            	super.setup();
			}

            async _onClickPay() {
				if (this.partner){
					let currency = this.env.pos.currency
					let credit_limit = this.partner.net_credit_limit
					if (currency.name = 'NPR'){
						credit_limit = (this.partner.net_credit_limit * currency.rate.toFixed(4)).toFixed(2)
					}
					let credit_check = this.partner.credit_check
					let credit = this.partner.due_amount
					let amount_total = this.currentOrder.get_total_with_tax()
					// console.log(this.partner.due_amount, this.partner.net_credit_limit)
					if (credit_check && credit_limit <= amount_total){
						return this.showPopup('ErrorPopup', {

							'title': this.env._t('Deny Order'),

							'body': this.env._t("Customer credit limit exceeded.[Credit Limit : "+credit_limit+"]"),

						});
					}
					else{
						let reamaining_cr = credit_limit - credit
						if (parseFloat(reamaining_cr.toFixed(2)) < parseFloat(amount_total.toFixed(2)) && credit_check ){
							return this.showPopup('ErrorPopup', {

								'title': this.env._t('Deny Order'),
	
								'body': this.env._t("Customer credit limit exceeded."),
	
							});
						}
						else{
							super._onClickPay()
						}
					}
			    }
				else{
					return this.showPopup('ErrorPopup', {

						'title': this.env._t('Deny Order'),

						'body': this.env._t("Customer Required"),

					});
					// super._onClickPay()
				}
			}
	};
	Registries.Component.extend(ProductScreen, PartnerCreditLimit);
	return ProductScreen;
});