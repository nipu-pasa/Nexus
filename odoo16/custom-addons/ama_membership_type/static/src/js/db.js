odoo.define('ama_membership_type.DB', function (require) {
    'use strict';

    var DB = require('point_of_sale.DB');
    var utils = require('web.utils');

    DB.include({

        _partner_search_string: function(partner){
            var str =  partner.name + '|' || '';

            if(partner.member_number){
                str += '|' + partner.member_number + '|';
            }
            if (partner.parent_member_number){
                str += '|' + partner.parent_member_number + '|';
            }
            if(partner.parent_name){
                str += '|' + partner.parent_name + '|';
            }
            str = '' + partner.id + ':' + str.replace(':', '').replace(/\n/g, ' ') + '\n';
            return str;
        },

        search_partner: function(query){
            try {
                query = query.replace(/[\[\]\(\)\+\*\?\.\-\!\&\^\$\|\~\_\{\}\:\,\\\/]/g,'.');
                query = query.replace(/ /g,'.+');
                // var re = RegExp("([0-9]+):.*?"+utils.unaccent(query)+ "\\b","gi");
                var re = RegExp("([0-9]+):.*?\\b" + utils.unaccent(query) + "\\b", "gi");
            }catch(_e){
                return [];
            }
            var results = [];
            const searchStrings = Object.values(this.partner_search_strings).reverse();
            let searchString = searchStrings.pop();
            while (searchString && results.length < this.limit) {
                var r = re.exec(searchString);
                if(r){
                    var id = Number(r[1]);
                    results.push(this.get_partner_by_id(id));
                } else {
                    searchString = searchStrings.pop();
                }
            }
            return results;
        },

    });
});