/** @odoo-module **/

import { Dropdown } from "@web/core/dropdown/dropdown";
import { DropdownItem } from "@web/core/dropdown/dropdown_item";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component } from "@odoo/owl";
import { _t } from "web.core";
var rpc = require("web.rpc");

const { useState, onWillStart } = owl;

export class UserMenuCustom extends Component {
  setup() {
    this.action = useService("action");
    this.user = useService("user");
    this.orm = useService("orm");
    this.leaveState = useState({
      holidays: [],
    });

    onWillStart(async () => {
      await this.loadFilterData();
    });
  }

  async loadFilterData() {
    const data = await this.orm.call(
      "hr.employee",
      "get_user_employee_details_leave",
      []
    );
    this.leavetoday = data["leaves_today"];
    this.leaveupcomming = data["upcoming_leave"];
    this.birthdaytoday = data["bday_today_len"];
    this.birthdayupcomming = data["bday_upcoming_len"];
    this.anniversarytoday = data["w_ani_today_len"];
    this.anniversaryupcomming = data["w_ani_upcoming_len"];
    this.bdaytoday = data["bday_today"];
    this.bdayupcomming = data["bday_upcoming"];
    this.wanitoday = data["w_ani_today"];
    this.waniupcomming = data["w_ani_upcoming"];
    this.flag = data["flag"];
  }

  getTodayBday() {
    return this.bdaytoday;
  }

  getUpBday() {
    return this.bdayupcomming;
  }

  getTodayWani() {
    return this.wanitoday;
  }

  getUpWani() {
    return this.waniupcomming;
  }

  onClickWishHim(e) {
    var self = this;
    var eid = $(e.target).attr("emp_id");
    eid = parseInt(eid);
    rpc
      .query({
        model: "hr.employee",
        method: "wish_bday",
        args: [[eid]],
      })
      .then(function (data) {
        self.resPrev = data;
      });
  }

  onClickWishHimAnn(e) {
    var self = this;
    var eid = $(e.target).attr("emp_id");
    eid = parseInt(eid);
    rpc
      .query({
        model: "hr.employee",
        method: "wish_w_ani",
        args: [[eid]],
      })
      .then(function (data) {
        self.resPrev = data;
      });
  }

  async LeaveTodayItem(e) {
    var self = this;
    var todaym = new Date();
    var todayn = new Date();
    e.stopPropagation();
    e.preventDefault();
    var options = {
      on_reverse_breadcrumb: this.on_reverse_breadcrumb,
    };
    this.action.doAction(
      {
        name: _t("Leaves Today"),
        type: "ir.actions.act_window",
        res_model: "hr.leave",
        view_mode: "tree,form,calendar",
        views: [
          [false, "list"],
          [false, "form"],
        ],
        domain: [
          '|',
          ['employee_id.op_manager_id.user_id.id','=', uid],
          ['employee_id.parent_id.user_id.id','=', uid], 
          ['request_date_from','<=', todaym], 
          ['request_date_to', '>=', todayn], 
          ['state','in',['validate','validate1']],
        ],
        target: "current",
      },
      options
    );
  }

  async LeaveTodayManagerItem(e) {
    var self = this;
    var todaym = new Date();
    var todayn = new Date();
    e.stopPropagation();
    e.preventDefault();
    var options = {
      on_reverse_breadcrumb: this.on_reverse_breadcrumb,
    };
    this.action.doAction(
      {
        name: _t("Leaves Today"),
        type: "ir.actions.act_window",
        res_model: "hr.leave",
        view_mode: "tree,form,calendar",
        views: [
          [false, "list"],
          [false, "form"],
        ],
        domain: [
          ['request_date_from','<=', todaym], 
          ['request_date_to', '>=', todayn], 
          ['state','in',['validate','validate1']],
        ],
        target: "current",
      },
      options
    );
  }

  async LeaveUpcommingItem(e) {
    var self = this;
    var today = new Date();
    var date = new Date();
    today.setDate(date.getDate() + 1);
    date.setDate(date.getDate() + 7);
    e.stopPropagation();
    e.preventDefault();
    var options = {
      on_reverse_breadcrumb: this.on_reverse_breadcrumb,
    };
    this.action.doAction(
      {
        name: _t("Upcoming Leaves"),
        type: "ir.actions.act_window",
        res_model: "hr.leave",
        view_mode: "tree,form,calendar",
        views: [
          [false, "list"],
          [false, "form"],
        ],
        domain: [
          '|',
          ['employee_id.op_manager_id.user_id.id','=', uid], 
          ['employee_id.parent_id.user_id.id','=', uid], 
          ['request_date_to','>=', today], 
          ['request_date_to', '<=', date], 
          ['state','in',['validate','validate1']],
        ],
        target: "current",
      },
      options
    );
  }

  async LeaveUpcommingManagerItem(e) {
    var self = this;
    var today = new Date();
    var date = new Date();
    today.setDate(date.getDate() + 1);
    date.setDate(date.getDate() + 7);
    e.stopPropagation();
    e.preventDefault();
    var options = {
      on_reverse_breadcrumb: this.on_reverse_breadcrumb,
    };
    this.action.doAction(
      {
        name: _t("Upcoming Leaves"),
        type: "ir.actions.act_window",
        res_model: "hr.leave",
        view_mode: "tree,form,calendar",
        views: [
          [false, "list"],
          [false, "form"],
        ],
        domain: [
          ['request_date_to','>=', today], 
          ['request_date_to', '<=', date], 
          ['state','in',['validate','validate1']],
      ],
        target: "current",
      },
      options
    );
  }
}
UserMenuCustom.template = "cx_scheduled_act.CxScheduledActMenu";
UserMenuCustom.components = { Dropdown, DropdownItem };

export const systrayItem = {
  Component: UserMenuCustom,
};
registry
  .category("systray")
  .add("cx_scheduled_act.CxScheduledActMenu", systrayItem, { sequence: 40 });
