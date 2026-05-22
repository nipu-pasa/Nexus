/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { ProductConfiguratorDialog } from "@sale/js/product_configurator_dialog/product_configurator_dialog";
import { SaleOrderLineProductField } from "@sale/js/sale_product_field";
import { rpc } from "@web/core/network/rpc";
import { serializeDateTime } from "@web/core/l10n/dates";
import { x2ManyCommands } from "@web/core/orm_service";


async function applyProduct(record, product, packaging = {}) {
  const customAttributesCommands = [x2ManyCommands.set([])];

  for (const ptal of product.attribute_lines) {
    const selectedCustomPTAV = ptal.attribute_values.find(
      (ptav) =>
        ptav.is_custom && ptal.selected_attribute_value_ids.includes(ptav.id)
    );
    if (selectedCustomPTAV) {
      customAttributesCommands.push(
        x2ManyCommands.create(undefined, {
          custom_product_template_attribute_value_id: [
            selectedCustomPTAV.id,
            "placeholder",
          ],
          custom_value: ptal.customValue,
        })
      );
    }
  }

  const noVariantPTAVIds = product.attribute_lines
    .filter((ptal) => ptal.create_variant === "no_variant")
    .flatMap((ptal) => ptal.selected_attribute_value_ids);
  await record._update({
    product_id: [product.id, product.display_name],
    product_uom_qty: product.quantity,
    product_no_variant_attribute_value_ids: [
      x2ManyCommands.set(noVariantPTAVIds),
    ],
    product_custom_attribute_value_ids: customAttributesCommands,
    product_packaging_id: packaging.product_packaging_id
      ? [
          packaging.product_packaging_id,
          packaging.product_packaging_name || "Packaging",
        ]
      : false,
    product_packaging_qty: parseFloat(packaging.product_packaging_qty),
    product_uom_qty:parseFloat(packaging.qty),
    apply_packaging_from_wizard: true,
  });
}

patch(ProductConfiguratorDialog.prototype, {
  setup() {
    super.setup();
    this.state.packagings = [];
    this.state.packagingId = null;
    this.state.packagingQty = 0;

    this.state.qty = 0;
  },

  _onPackagingIdChange(ev) {
    // state.packagingId is already updated due to t-model binding
    const packagingQty = this.state.packagingQty;

    // Simulate an event to pass to _onPackagingQtyChange
    this._onPackagingQtyChange({ target: { value: packagingQty } });
  },

  _onPackagingQtyChange(ev) {
    const productTmplId = this.props.productTemplateId;
    const inputPackagingQty = parseInt(ev.target.value, 10);
    const product = this._findProduct(productTmplId);
    // console.log("🔍 Found Product:", product);

    const selectedPackaging = this.state.packagings.find(
      (pkg) => pkg.id === parseInt(this.state.packagingId)
    );
    // console.log("📦 Selected Packaging:", selectedPackaging);

    const perPackQty = selectedPackaging ? selectedPackaging.qty : 1;
    // console.log("🧮 Per Pack Qty:", perPackQty);

    // console.log("🔢 Input Packaging Qty:", inputPackagingQty);

    const finalQty = perPackQty * inputPackagingQty;
    // console.log("✅ Final Qty (perPackQty * inputPackagingQty):", finalQty);
    this.state.qty = finalQty;
    this._onCustomQuantityChange({ target: { value: finalQty } });
  },

  _onCustomQuantityChange(ev) {
    const productTmplId = this.props.productTemplateId;
    let inputQty = parseInt(ev.target.value, 10) || 0;

    const product = this._findProduct(productTmplId);
    const isMainProduct = productTmplId === this.env.mainProductTmplId;

    // Prevent 0 or negative quantity
    if (inputQty <= 0) {
      if (isMainProduct) {
        inputQty = 1;
      } else {
        this._removeProduct(productTmplId);
        return;
      }
    }

    const packagingOption = product.packaging_options?.find(
      (opt) => opt.is_selected
    );
    const packagingQty = product.packaging_qty || 0;

    let finalQty = inputQty;

    if (packagingOption && packagingQty === 1) {
      finalQty = packagingOption.qty * packagingQty;
    }

    this._updateCombination(product, finalQty).then(({ price }) => {
      product.quantity = finalQty;
      product.price = parseFloat(price);
      this.render(); // re-render to update the UI
    });
  },

  async _loadData(onlyMainProduct) {
    const result = await super._loadData(onlyMainProduct);
    const packagingData = await rpc("/sale_product_packaging/get_packaging", {
      product_tmpl_id: this.props.productTemplateId,
    });
    this.state.packagings = packagingData.packaging_options || [];
    this.state.packagingId = packagingData.product_packaging_id || null;
    this.state.packagingQty = 0;
    return result;
  },

  async onConfirm(options) {
    if (!this.isPossibleConfiguration()) return;
    for (const product of this.state.products) {
      if (
        !product.id &&
        product.attribute_lines.some(
          (ptal) => ptal.create_variant === "dynamic"
        )
      ) {
        const productId = await this._createProduct(product);
        product.id = parseInt(productId);
      }
    }
    const packagingOptions = {
        product_packaging_id: parseInt(this.state.packagingId),
        quantity: parseFloat(this.state.qty),
      product_packaging_name:
        this.state.packagings.find(
          (p) => p.id === parseInt(this.state.packagingId)
        )?.name || "",
        product_packaging_qty: this.state.packagingQty,
        qty:this.state.qty,
    };
    await this.props.save(
      this.state.products.find(
        (p) => p.product_tmpl_id === this.env.mainProductTmplId
      ),
      this.state.products.filter(
        (p) => p.product_tmpl_id !== this.env.mainProductTmplId
      ),
      {
        ...options,
        ...packagingOptions,
      }
    );
    this.props.close();
  },
});



patch(SaleOrderLineProductField.prototype, {
  async _openProductConfigurator(edit = false) {
    const saleOrderRecord = this.props.record.model.root;
    const saleOrderLine = this.props.record.data;
    const ptavIds = this._getVariantPtavIds(saleOrderLine);
    let customPtavs = [];

    if (edit) {
      ptavIds.push(...this._getNoVariantPtavIds(saleOrderLine));
      customPtavs = await this._getCustomPtavs(saleOrderLine);
    }

    this.dialog.add(ProductConfiguratorDialog, {
      productTemplateId: saleOrderLine.product_template_id[0],
      ptavIds,
      customPtavs,
      quantity: saleOrderLine.product_uom_qty,
      productUOMId: saleOrderLine.product_uom[0],
      companyId: saleOrderRecord.data.company_id[0],
      pricelistId: saleOrderRecord.data.pricelist_id[0],
      currencyId: saleOrderLine.currency_id[0],
      soDate: serializeDateTime(saleOrderRecord.data.date_order),
      edit: edit,
      save: async (mainProduct, optionalProducts, options) => {
        await Promise.all([
          applyProduct(this.props.record, mainProduct, options),
          ...optionalProducts.map(async (product) => {
            const line = await saleOrderRecord.data.order_line.addNewRecord({
              position: "bottom",
            });
            await applyProduct(line, product);
          }),
        ]);
        this._onProductUpdate();
        saleOrderRecord.data.order_line.leaveEditMode();
      },
      discard: () => {
        saleOrderRecord.data.order_line.delete(this.props.record);
      },
    });
  },
});
