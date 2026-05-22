/** @odoo-module **/

import { Dropdown } from "@web/core/dropdown/dropdown";
import { DropdownItem } from "@web/core/dropdown/dropdown_item";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, useState, onWillStart } from "@odoo/owl";
import { _t } from "web.core";
import rpc from "web.rpc";

class UserMenuCustom extends Component {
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

  async onClickWishHim(event) {
    const eid = parseInt(event.target.getAttribute("emp_id"));
    await rpc.query({
      model: "hr.employee",
      method: "wish_birthday",
      args: [[eid]],
    });
  }

  async onClickWishHimAnn(event) {
    const eid = parseInt(event.target.getAttribute("emp_id"));
    await rpc.query({
      model: "hr.employee",
      method: "wish_work_anniversary",
      args: [[eid]],
    });
  }

  async openLeavesTodayAction(event) {
    event.stopPropagation();
    event.preventDefault();

    const today = new Date();
    const domain = this.flag
      ? [
          ["request_date_from", "<=", today],
          ["request_date_to", ">=", today],
          ["state", "in", ["validate"]],
        ]
      : [
          ["request_date_from", "<=", today],
          ["request_date_to", ">=", today],
          ["state", "in", ["validate"]],
          "|",
          ["employee_id.op_manager_id.user_id.id", "=", this.user.id],
          ["employee_id.parent_id.user_id.id", "=", this.user.id],
        ];

    await this.action.doAction({
      name: _t("Leaves Today"),
      type: "ir.actions.act_window",
      res_model: "hr.leave",
      view_mode: "tree,form,calendar",
      views: [
        [false, "list"],
        [false, "form"],
      ],
      domain: domain,
      target: "current",
    });
  }

  async openUpcomingLeavesAction(event) {
    event.stopPropagation();
    event.preventDefault();

    const today = new Date();
    const weekAhead = new Date();
    today.setDate(today.getDate() + 1);
    weekAhead.setDate(weekAhead.getDate() + 7);

    const domain = this.flag
      ? [
          ["request_date_to", ">=", today],
          ["request_date_to", "<=", weekAhead],
          ["state", "in", ["confirm","validate", "validate1"]],
        ]
      : [
          ["request_date_to", ">=", today],
          ["request_date_to", "<=", weekAhead],
          ["state", "in", ["confirm","validate", "validate1"]],
          "|",
          ["employee_id.op_manager_id.user_id.id", "=", this.user.id],
          ["employee_id.parent_id.user_id.id", "=", this.user.id],
        ];

    await this.action.doAction({
      name: _t("Upcoming Leaves"),
      type: "ir.actions.act_window",
      res_model: "hr.leave",
      view_mode: "tree,form,calendar",
      views: [
        [false, "list"],
        [false, "form"],
      ],
      domain: domain,
      target: "current",
    });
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
