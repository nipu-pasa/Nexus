odoo.define('custom_receipts_for_pos.receipt', function (require) {
  'use strict'
  const Registries = require('point_of_sale.Registries')
  var PosDB = require('point_of_sale.DB')
  const OrderReceipt = require('point_of_sale.OrderReceipt')

  const { onMounted } = owl
  const months = [
    'Jan',
    'Feb',
    'Mar',
    'Apr',
    'May',
    'Jun',
    'Jul',
    'Aug',
    'Sep',
    'Oct',
    'Nov',
    'Dec',
  ]

  function numberToUSCurrencyText(number) {
    const units = [
      '',
      'thousand',
      'million',
      'billion',
      'trillion',
      'quadrillion',
      'quintillion',
    ]

    if (number === 0) {
      return 'zero'
    }

    if (number < 0 || number > Number.MAX_SAFE_INTEGER) {
      return 'Number out of range'
    }

    const parts = []
    let num = Math.floor(Math.abs(number))
    let unitIndex = 0

    while (num > 0) {
      const chunk = num % 1000

      if (chunk !== 0) {
        const chunkText = convertChunkToText(chunk)
        const unit = units[unitIndex]

        if (unitIndex === 0) {
          parts.unshift(chunkText)
        } else {
          parts.unshift(chunkText + ' ' + unit)
        }
      }

      num = Math.floor(num / 1000)
      unitIndex++
    }

    let result = parts.join(', ')

    if (number < 0) {
      result = 'negative ' + result
    }

    const cents = Math.round((Math.abs(number) % 1) * 100)
    const centsText =
      cents > 0 ? ' and ' + convertChunkToText(cents) + ' cents' : ''

    return result + centsText + ' Only'
  }

  function convertChunkToText(chunk) {
    const singleDigits = [
      '',
      'One',
      'Two',
      'Three',
      'Four',
      'Five',
      'Six',
      'Seven',
      'Eight',
      'Nine',
    ]
    const teenDigits = [
      'Ten',
      'Eleven',
      'Twelve',
      'Thirteen',
      'Fourteen',
      'Fifteen',
      'Sixteen',
      'Seventeen',
      'Eighteen',
      'Nineteen',
    ]
    const tensDigits = [
      '',
      '',
      'Twenty',
      'Thirty',
      'Forty',
      'Fifty',
      'Sixty',
      'Seventy',
      'Eighty',
      'Ninety',
    ]

    let text = ''

    const hundreds = Math.floor(chunk / 100)
    const tens = Math.floor((chunk % 100) / 10)
    const ones = chunk % 10

    if (hundreds !== 0) {
      text += singleDigits[hundreds] + ' hundred'
    }

    if (tens === 1) {
      text += (text !== '' ? ' ' : '') + teenDigits[ones]
    } else if (tens > 1) {
      text += (text !== '' ? ' ' : '') + tensDigits[tens]
      if (ones !== 0) {
        text += '-' + singleDigits[ones]
      }
    } else if (ones !== 0) {
      text += (text !== '' ? ' ' : '') + singleDigits[ones]
    }

    return text
  }

  PosDB.include({
    init: function (options) {
      var self = this
      this._super(options)
      this.receipt_design = null
    },
  })

  const PosResOrderReceipt = (OrderReceipt) =>
    class extends OrderReceipt {
      setup() {
        super.setup()
        onMounted(() => {
          var self = this

          var invoice_data
          // Checking for POS Invoice Condition is TRUE
          if (
            self.env.pos.get_order().is_to_invoice() &&
            self.env.pos.config.is_custom_receipt
          ) {
            this.rpc({
              model: 'pos.order',
              method: 'search_read',
              // args: [domain=[('id', 'in', order_ids)], fields=['id', 'pos_reference', 'account_move']]
            }).then(function (output) {
              var invoice_num = output[0]['account_move'][1].split(' ')[0]
              self.env.pos.get_order().invoice_number = invoice_num
              invoice_data = invoice_num

              var receipt_design = self.env.pos.config.design_receipt
              var order = self._receiptEnv.order

              var data = {
                widget: self.env,
                pos: order.pos,
                order: order,
                receipt: order.export_for_printing(),
                orderlines: order.get_orderlines(),
                paymentlines: order.get_paymentlines(),
                moment: moment,
                month: months[order.export_for_printing().date.month],
                subtotal_in_word: numberToUSCurrencyText(
                  order.export_for_printing().subtotal,
                ),
                invoice_data: invoice_data,
              }
              var parser = new DOMParser()
              var xmlDoc = parser.parseFromString(receipt_design, 'text/xml')
              var s = new XMLSerializer()
              var newXmlStr = s.serializeToString(xmlDoc)
              var qweb = new QWeb2.Engine()
              qweb.add_template(
                '<templates><t t-name="receipt_design">' +
                  newXmlStr +
                  '</t></templates>',
              )
              var receipt = qweb.render('receipt_design', data)
              $('div.pos-receipt').replaceWith(receipt)
              // self.showScreen(self.nextScreen)
            })
          }

          // Checking for POS Invoice Condition is FALSE
          if (
            self.env.pos.config.is_custom_receipt &&
            !self.env.pos.get_order().is_to_invoice()
          ) {
            var receipt_design = self.env.pos.config.design_receipt
            var order = self._receiptEnv.order

            var data = {
              widget: self.env,
              pos: order.pos,
              order: order,
              receipt: order.export_for_printing(),
              orderlines: order.get_orderlines(),
              paymentlines: order.get_paymentlines(),
              moment: moment,
              month: months[order.export_for_printing().date.month],
              subtotal_in_word: numberToUSCurrencyText(
                order.export_for_printing().subtotal,
              ),
            }
            var parser = new DOMParser()
            var xmlDoc = parser.parseFromString(receipt_design, 'text/xml')
            var s = new XMLSerializer()
            var newXmlStr = s.serializeToString(xmlDoc)
            var qweb = new QWeb2.Engine()
            qweb.add_template(
              '<templates><t t-name="receipt_design">' +
                newXmlStr +
                '</t></templates>',
            )
            var receipt = qweb.render('receipt_design', data)
            $('div.pos-receipt').replaceWith(receipt)
          }
        })
      }
    }
  Registries.Component.extend(OrderReceipt, PosResOrderReceipt)
})
