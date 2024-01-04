odoo.define("ls_pos_stock.product_item", function (require) {
  "use strict";

  const Registries = require("point_of_sale.Registries");
  const ProductsWidget = require("point_of_sale.ProductsWidget");

  const { onWillStart, useState } = owl;

  const ProductsWidgetNew = (ProductsWidget) =>
    class extends ProductsWidget {
      setup() {
        super.setup();
        this.state = useState({ searchWord: '', previousSearchWord: "", currentOffset: 0, hide_stock_pos: "" });
        onWillStart(this.willStart);
      }

      async willStart() {
        const hide_stock_pos = await this.env.services.rpc({
          model: "pos.config",
          method: "get_display_stock_pos",
          args: [[]],
        });
        this.state.hide_stock_pos = hide_stock_pos;
      }
    };

  Registries.Component.extend(ProductsWidget, ProductsWidgetNew);
});
