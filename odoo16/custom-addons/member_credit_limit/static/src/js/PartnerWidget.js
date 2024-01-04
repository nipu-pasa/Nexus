// BiProductScreen js
odoo.define('member_credit_limit.PartnerSyncWidget', function(require) {
	"use strict";

	const ProductScreen = require('point_of_sale.ProductScreen');
	const PosComponent = require('point_of_sale.PosComponent');
    const { useListener } = require("@web/core/utils/hooks");
    const Registries = require('point_of_sale.Registries');
    const { onMounted } = owl;
    const {Product} = require('point_of_sale.models');
    const { onWillUnmount, useState } = owl;

	const PartnerSyncWidget = (ProductScreen) =>
		class extends ProductScreen {
			setup() {
	            super.setup();
	            var self = this;
				onMounted(() => this._mounted());
	        }

			_mounted() {
				var self = this;
				self.env.services['bus_service'].addEventListener('notification', ({ detail: notifications }) => {
					self.syncPartnerData(notifications);
				});
			}

			syncPartnerData(notifications){
				let self = this;
				notifications.forEach(function (ntf) {
					ntf = JSON.parse(JSON.stringify(ntf))
					if(ntf && ntf.type && ntf.type == "res.partner/sync_data"){
						let p_id = ntf.payload.partner[0];
						client = self.env.pos.db.get_partner_by_id(p_id.id);
						// client.net_credit_limit = 66666
					}
				});
				self.env.pos.is_sync = true;
			}

			updatePartner(partner){
				let self = this;
				// self.env.pos._loadResPartner([partner]);
			}

			get is_sync() {
				return this.env.pos.is_sync;
			}
			
			willUnmount() {
				super.willUnmount();
				this.env.pos.off('change:is_sync', null, this);
			}

	};
	Registries.Component.extend(ProductScreen, PartnerSyncWidget);
	return ProductScreen;

});
