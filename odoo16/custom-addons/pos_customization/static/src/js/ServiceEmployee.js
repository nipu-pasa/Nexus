odoo.define('pos_customization.ServiceEmployee', function(require) {
    'use strict';

    const ProductScreen = require('point_of_sale.ProductScreen');
    const { useListener } = require("@web/core/utils/hooks");
    const Registries = require('point_of_sale.Registries');
    // const core = require('web.core');

    const ServiceEmployee = (ProductScreen) =>
    class extends ProductScreen {
        
        setup() {
            super.setup();
            useListener('click-employee', this.onClickBtn );
        }   
        
        async onClickBtn() {
            // var employees = await this.rpc({
            //     route:"/pos/rpc/employee",
            //     params:{},
            // })

            // var employee_lst = [];
            
            const employeesList = this.env.pos.employees
            .filter((employee) => employee.id !== this.env.pos.get_cashier().id)
            .map((employee) => {
                return {
                    id: employee.id,
                    item: employee,
                    label: employee.name,
                    isSelected: false,
                };
            });

            console.log(employeesList)
            const selectedOrderline = this.currentOrder.get_selected_orderline();

            // employees.forEach(function(value){
            //     employee_lst.push({
            //         "id":value.id,
            //         "label":value.name,
            //         "item":value})
            //     })

            let {confirmed, payload:selectedOption} = await this.showPopup("SelectionPopup",{
                title: this.env._t('Service By'),
                list : employeesList
            });

            if (confirmed) {
                if (selectedOrderline){
                    let startingValue = selectedOrderline.get_customer_note()
                    if (startingValue) {
                        selectedOrderline.set_customer_note(startingValue + " ("+selectedOption.name+")");
                    }else{
                        selectedOrderline.set_customer_note(" ("+selectedOption.name+")");
                    }
                }
            }
        }
    }

    Registries.Component.extend(ProductScreen, ServiceEmployee);
    return ProductScreen;
});
