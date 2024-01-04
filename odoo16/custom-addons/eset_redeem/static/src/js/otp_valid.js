odoo.define('eset_redeem.otp_verify', function (require) {
    "use strict";

    const rpc = require('web.rpc');
    let kid = 0;
    let otp_countdown = 180;
    let countdown = 300;
    const default_countdown = 180;
    const otpcountdownElement = document.getElementById('otp-countdown');
    const countdownElement = document.getElementById('countdown');
    const resendotpElement = $("#resend-otp");
    const otpcountdiv = document.getElementById('countdown_div');
    const url = window.location.origin;

    resendotpElement.on("click", function () {
        otp_countdown = default_countdown;
        startCountdown(resendotpElement);
        resendotpElement.prop('disabled', true)
            .css("pointer-events", "none")
            .css("color", "#ccc");
        otpcountdiv.style.display = "flex";
        $.ajax({
            url: "/resend-otp-code",
            method: "POST",
            dataType: "json",
            data: { resend: 'true' },
            success: function (data) {
                if (data.result) {
                    kid = data.result;
                }
            },
        });
    });

    function startCountdown(element) {
        const otptimer = setInterval(function () {
            otpcountdownElement.textContent = otp_countdown;
            if (otp_countdown <= 0) {
                clearInterval(otptimer);
                element.prop('disabled', false)
                    .css("pointer-events", "auto")
                    .css("color", "#0976a6");
                otpcountdiv.style.display = "none";
                if (kid) {
                    rpc.query({
                        model: 'subscription.details',
                        method: 'generate_otp',
                        args: [kid],
                    });
                }
            }
            otp_countdown--;
        }, 1000);
    }

    if (countdownElement) {
        function updateCountdown() {
            countdownElement.textContent = countdown;
            if (countdown <= 0) {
                clearInterval(timer);
                document.getElementsByName("key")[0].value = "*******************";
                window.location.href = `${url}/my/redeem`;
            }
            countdown--;
        }

        const timer = setInterval(updateCountdown, 1000);
    }

    if (otpcountdownElement) {
        $.ajax({
            url: "/resend-otp-code",
            method: "POST",
            dataType: "json",
            data: { resend: 'false' },
            success: function (data) {
                if (data.result) {
                    kid = data.result;
                    let currentCountdown = default_countdown;
                    const default_timer = setInterval(function () {
                        if (currentCountdown <= 0) {
                            clearInterval(default_timer);
                            rpc.query({
                                model: 'subscription.details',
                                method: 'generate_otp',
                                args: [kid],
                            });
                        }
                        currentCountdown--;
                    }, 1000);
                }
            },
        });
    }
});
