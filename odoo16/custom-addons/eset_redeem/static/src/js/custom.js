odoo.define("eset_redeem.custom", function (require) {
  "use strict";

  $(document).ready(function () {
    // DOM elements
    let eset_otp_countdown = 300;
    const $securityKey = $("#security_key");
    const $referenceCode = $("#ref");
    const $CountryCode = $("#country_code_form");
    const $Mobile = $("#mobile_code");
    const $keyValidation = $("#key-validation");
    const $codeValidation = $("#code-validation");
    const $validationFailed = $("#ValidationFailed");
    const $validationSuccess = $("#ValidationSuccess");
    const $productImg = $("#productImg");
    const $productDiv = $(".ProductDiv");
    const $CaptchaDiv = $("#captcha-div");
    const $SubmitBtn = $("#submitDiv");
    const $verifyCode = $("#verify_code");
    const $otpCode = $("#otp");
    const $Label = $("#label");
    const $Key = $("#finalActivationKey");
    const otpcountdownElement = document.getElementById('eset-otp-countdown');

    // Initialize Select2
    $(".js-example-basic-single").select2();

    // Click event handler for "Verify" button
    $verifyCode.click(verifyCode);

    // Click event handler for "Reset" button
    $("#reset_code").click(resetCode);

    // Click event handler for "Submit" button
    $('#EsetSubmitBtn').click(submitForm);

    // Click event handler for "Submit" button
    $('#EsetOtpVerifyBtn').click(submitOtpForm);

    function hideElements(...elements) {
      elements.forEach((element) => element.hide());
    }

    function showElements(...elements) {
      elements.forEach((element) => element.show());
    }

    function verifyCode() {
      const securityKeyVal = $securityKey.val();
      const referenceCodeVal = $referenceCode.val();

      hideElements($keyValidation, $codeValidation, $validationFailed, $CaptchaDiv, $SubmitBtn);

      if (!securityKeyVal && !referenceCodeVal) {
        showElements($keyValidation, $codeValidation);
      } else if (!securityKeyVal) {
        showElements($keyValidation);
      } else if (!referenceCodeVal) {
        showElements($codeValidation);
      } else {
        $.ajax({
          url: "/validate-security-key",
          method: "POST",
          dataType: "json",
          data: { security: securityKeyVal, reference: referenceCodeVal },
          success: function (data) {
            if (data.result === "Not Found") {
              $validationFailed.show();
            } else {
              hideElements($verifyCode);
              showElements($validationSuccess, $CaptchaDiv, $SubmitBtn);
              $securityKey.add($referenceCode).attr("readonly", "true");
              $productImg.attr("src", `/web/image/product.product/${data.product_id}/image_128`);
              $productDiv.html(
                `<span class="ProductDetails">Product Name: &nbsp;&nbsp;<strong>${data.product_name}</strong></span>`
              );
            }
          },
        });
      }

      return false;
    }
    
    function resetCode() {
      $securityKey.add($referenceCode).val("");
      $verifyCode.show();
      hideElements($validationSuccess, $validationFailed, $keyValidation, $codeValidation, $CaptchaDiv, $SubmitBtn);
      $securityKey.add($referenceCode).attr("readonly", false);
      return false;
    }

    function submitForm(e) {
      const securityKeyVal = $securityKey.val();
      const referenceCodeVal = $referenceCode.val();
      const CountryCodeVal = $CountryCode.val() || '';
      const MobileVal = $Mobile.val() || '';

      $('#EsetSubmitBtn').prop('disabled', true);
      e.preventDefault();

      $.ajax({
        url: "/check-subscription-details",
        method: "POST",
        dataType: "json",
        data: {
          security: securityKeyVal,
          reference: referenceCodeVal,
          country_code: CountryCodeVal,
          mobile: MobileVal,
        },
        success: function (data) {
          if (data.result === "Not Found") {
            $validationSuccess.hide();
            $validationFailed.show();
          } 
          // $('#EsetSubmitBtn').prop('disabled', false);
          $('#eset-activation-form').hide();
          $('#eset-information-form').hide();
          $('#eset-otp-form').show();
        },
        error: function () {
          // Handle error and re-enable the submit button on error
          alert("Error occurred during the AJAX request.");
          $('#EsetSubmitBtn').prop('disabled', false);
        },
      });
    }

    function submitOtpForm(e) {
      const OtpVal = $otpCode.val();
      const LabelVal = $Label.val();
      $.ajax({
        url: "/validate-otp-key",
        method: "POST",
        dataType: "json",
        data: {
          OTP: OtpVal,
          Label: LabelVal
        },
        success: function (data) {
          if (data.result === "Not Found") {
            $('#eset-otp-validation').show();
          }

          if (data.result === "Found") {
            $Key.val(data.key);
            updateOtpCountdown();
            $('#eset-activation-key').show();
            $('#eset-otp-form').hide();
          }
        },
      });
      return false;
    }

    function updateOtpCountdown() {
      const otptimer = setInterval(function () {
        otpcountdownElement.textContent = eset_otp_countdown;
        if (eset_otp_countdown <= 0) {
            clearInterval(otptimer);
            document.getElementsByName("key")[0].value = "*******************";
            window.location.href = `/my/redeem`;
        }
        eset_otp_countdown--;
    }, 1000);
    }    
  });
});
