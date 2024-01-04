odoo.define('oxp.WBSampleButton', function(require){
"use strict"; 
    
    const PosComponent = require('point_of_sale.PosComponent')
    const ProductScreen = require('point_of_sale.ProductScreen');
    const Registries = require('point_of_sale.Registries');
    const { useListener } = require("@web/core/utils/hooks")

    class WBSampleButton extends PosComponent{

        setup(){
            super.setup();
            useListener("click", this.wb_sample_button_click);
        }

        async wb_sample_button_click(){

                this.showPopup("ErrorPopup" ,{
                    title:"Error Message",
                    body:"The Simple Error Message",
                });




            const { confirmed } =  await this.showPopup("ConfirmPopup",{
                    title:"Confirm Popup",
                    body:"Are you sure you want to continue?"
                });
            if (confirmed){
                console.log("Yes Confirmed Button has been pressed")
            } else {
                console.log("No the Confirmed button has not been pressed")
            }
            console.log("Confirmed Button",confirmed);




            
            this.showPopup("OfflineErrorPopup",{
                title:"Odoo Mates",
                body:"Dont take it seriously!!!",
            });







            const {test,demo: selectedOption }= await this.showPopup("SelectionPopup",{
                        title:"Do you wanna be a Developer",
                        list: [{'id':0,'label':'Yes','item':false},
                               {'id':1,'label':'No','item':false},
                               {'id':2,'label':'Not Sure','item':false}]

                        
            });
            console.log(test);
            console.log(selectedOption);

            const info = await this.env.pos.getClosePosInfo();
            this.showPopup("ClosePosPopup",{
                info:info,
                KeepBehind:true
            })
            }
    }
    
    WBSampleButton.template = "WBSampleButton";
    ProductScreen.addControlButton({
        component: WBSampleButton,
        position:["before","OrderLineCustomerButton"],
    });


    Registries.Component.add(WBSampleButton);
    return WBSampleButton;    
});
