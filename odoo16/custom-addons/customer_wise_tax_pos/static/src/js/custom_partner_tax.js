odoo.define('customer_wise_tax_pos.CustomPartnerTax', function(require) {
	"use strict";

	const {Orderline , Order } = require('point_of_sale.models');
	const Registries = require('point_of_sale.Registries');


	const CustomDisplayPrice = (Orderline) => class CustomDisplayPrice extends Orderline {
		constructor(obj, options) {
			super(...arguments);
		}
			
        get_custom_price(){
            if (this.get_unit_price()){
            var price_unit = this.get_quantity() * (this.get_unit_price() * (1.0 - (this.get_discount() / 100.0)));
				return price_unit;
            }else{
                return 0.0
            }
        }

        // get_display_price(){
        //     if (this.order.partner && this.order.partner.tax_amount && this.pos.config.is_customer_tax){
		// 		if (this.order.partner.amount_type === "percent"){
		// 			var line_price = this.get_custom_price();
		// 			var line_price_tax = line_price + (line_price * this.order.partner.tax_amount / 100);
		// 			return line_price_tax;
		// 		}else{
		// 			return super.get_unit_display_price(...arguments);
		// 		}
		// 	}
		// 	else{
		// 		return super.get_display_price(...arguments);
		// 	}
        // }

        // get_unit_display_price(){
        //     if (this.order.partner && this.order.partner.tax_amount && this.pos.config.is_customer_tax){
		// 		if (this.order.partner.amount_type === "percent"){
		// 			var line_price = this.get_custom_price();
		// 			var line_price_tax = line_price + (line_price * this.order.partner.tax_amount / 100);
		// 			return line_price_tax;
		// 		}else{
		// 			return super.get_unit_display_price(...arguments);
		// 		}
		// 	}
		// 	else{
		// 		return super.get_unit_display_price(...arguments);
		// 	}
        // }
	};
	Registries.Model.extend(Orderline, CustomDisplayPrice);

    const customTax = (Order) => class customTax extends Order {
		constructor(obj, options) {
			super(...arguments);
		}
		
		get_custom_tax(){
			var total = 0;
			this.orderlines.forEach(function (line) {
				total += line.get_custom_price();
                
            });
			if (this.partner.amount_type === "percent"){
				return (total * this.partner.tax_amount / 100) ;
			}else{
				return (this.partner.tax_amount) ;
			}
		}

		get_total_tax() {
			if (this.partner && this.partner.tax_amount && this.pos.config.is_customer_tax){
				return this.get_custom_tax();
			}
			else{
				return super.get_total_tax(...arguments);
			}
		}
	};
	Registries.Model.extend(Order, customTax);
});
