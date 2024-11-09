const RECORDS = {
  "revisions": [
    "5d716277366339b59120",
    "0658c7dcaceba64d3e77"
  ],
  "items": [
    {
      "title": "Refund timing",
      "path": "returns.md",
      "line": 4,
      "quote": "Refunds reach the original payment method within ten business days.",
      "status": "changed",
      "reason": "The old ten-day estimate is gone. Verify the new three-day limit before updating the answer.",
      "before": "# Returns\n## Refunds\n\nRefunds reach the original payment method within ten business days.\nA gift card refund goes back to the same gift card.\n\n## Return label\n\nPrint the prepaid return label from Order history.\nA label expires fourteen days after issue.\n\n## Damaged items\n\nPhotograph the packaging and the damaged item before sending the parcel back.\n",
      "after": "# Returns\n## Refunds\n\nRefunds reach the original payment method within three business days.\nA gift card refund goes back to the same gift card.\n\n## Return label\n\nPrint the prepaid return label from Order history.\nA label expires fourteen days after issue.\n\n## Damaged items\n\nPhotograph the packaging and the damaged item before sending the parcel back.\n",
      "target": "returns.md",
      "matches": []
    },
    {
      "title": "Duplicate charge",
      "path": "billing.md",
      "line": 4,
      "quote": "If two payments have settled for one invoice, send both transaction IDs to billing.",
      "status": "moved",
      "reason": "The words still match. An extra section at the top shifted this quote down four lines.",
      "before": "# Billing\n## Duplicate card charge\n\nIf two payments have settled for one invoice, send both transaction IDs to billing.\nNever include a full card number in a ticket.\n\n## Pending card payment\n\nA pending authorization drops off after seven business days.\nOnly settled entries appear on a monthly statement.\n\n## Correcting an invoice\n\nUpdate the billing address before exporting the invoice as a PDF.\nTax identification changes apply to the next invoice.\n",
      "after": "# Billing\n## Before you write in\n\nA receipt and an invoice have different reference numbers.\n\n## Duplicate card charge\n\nIf two payments have settled for one invoice, send both transaction IDs to billing.\nNever include a full card number in a ticket.\n\n## Pending card payment\n\nA pending authorization drops off after five business days.\nOnly settled entries appear on a monthly statement.\n\n## Correcting an invoice\n\nUpdate the billing address before exporting the invoice as a PDF.\nTax identification changes apply to the next invoice.\n",
      "target": "billing.md",
      "matches": [
        8
      ]
    },
    {
      "title": "Sensor lights",
      "path": "hardware.md",
      "line": 4,
      "quote": "Three amber flashes mean the sensor battery is low.",
      "status": "renamed",
      "reason": "The old path disappeared. Exactly one new file has identical contents.",
      "before": "# Devices\n## Status lights\n\nThree amber flashes mean the sensor battery is low.\nA steady blue light means the sensor has paired.\n\n## Pairing\n\nHold the recessed button for eight seconds to clear the previous pairing.\n",
      "after": "# Devices\n## Status lights\n\nThree amber flashes mean the sensor battery is low.\nA steady blue light means the sensor has paired.\n\n## Pairing\n\nHold the recessed button for eight seconds to clear the previous pairing.\n",
      "target": "sensors.md",
      "matches": [
        4
      ]
    },
    {
      "title": "Ownership transfer",
      "path": "transfers.md",
      "line": 3,
      "quote": "The recipient must accept the transfer invitation.",
      "status": "ambiguous",
      "reason": "Both sections now contain this sentence. The text alone cannot identify the right one.",
      "before": "# Ownership\n\nThe recipient must accept the transfer invitation.\nOnly the current owner can open a transfer.\n",
      "after": "# Ownership\n## Personal accounts\n\nThe recipient must accept the transfer invitation.\n\n## Team accounts\n\nThe recipient must accept the transfer invitation.\nOnly the current owner can open a transfer.\n",
      "target": "transfers.md",
      "matches": [
        4,
        8
      ]
    },
    {
      "title": "Trial length",
      "path": "trial.md",
      "line": 3,
      "quote": "A trial lasts twenty-one days.",
      "status": "removed",
      "reason": "The source file is gone and there is no identical copy in the new revision.",
      "before": "# Free trials\n\nA trial lasts twenty-one days.\nA trial workspace can have four editors.\n",
      "after": null,
      "target": "trial.md",
      "matches": []
    },
    {
      "title": "Password reset",
      "path": "access.md",
      "line": 9,
      "quote": "A password reset link expires in fifteen minutes.",
      "status": "unchanged",
      "reason": "The path, line number and quoted text all match the newer document.",
      "before": "# Account access\n## Lost device\n\nUse a recovery code to sign in after losing the authenticator.\nEach code works once.\n\n## Password reset\n\nA password reset link expires in fifteen minutes.\nRequesting another link invalidates the previous one.\n\n## Single sign-on\n\nWorkspace owners can enforce SSO after verifying the company domain.\n",
      "after": "# Account access\n## Lost device\n\nUse a recovery code to sign in after losing the authenticator.\nEach code works once.\n\n## Password reset\n\nA password reset link expires in fifteen minutes.\nRequesting another link invalidates the previous one.\n\n## Single sign-on\n\nWorkspace owners can enforce SSO after verifying the company domain.\n",
      "target": "access.md",
      "matches": [
        9
      ]
    }
  ],
  "cases": [
    {
      "bucket": "literal",
      "query": "How long do refunds take to reach the original payment method?",
      "path": "returns.md",
      "line": 4,
      "case": 1,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Refunds reach the original payment method within three business days."
    },
    {
      "bucket": "literal",
      "query": "When does a password reset link expire?",
      "path": "access.md",
      "line": 9,
      "case": 2,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "A password reset link expires in fifteen minutes."
    },
    {
      "bucket": "literal",
      "query": "When can I edit the delivery address?",
      "path": "delivery.md",
      "line": 4,
      "case": 3,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "You can edit the delivery address until the warehouse prints a shipping label."
    },
    {
      "bucket": "literal",
      "query": "How do I print a return label?",
      "path": "returns.md",
      "line": 9,
      "case": 4,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Print the prepaid return label from Order history."
    },
    {
      "bucket": "literal",
      "query": "What do three amber flashes mean?",
      "path": "sensors.md",
      "line": 4,
      "case": 5,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Three amber flashes mean the sensor battery is low."
    },
    {
      "bucket": "literal",
      "query": "When do seat reductions take effect?",
      "path": "plans.md",
      "line": 8,
      "case": 6,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Seat reductions take effect on the next renewal date."
    },
    {
      "bucket": "literal",
      "query": "How can I download a ZIP archive?",
      "path": "plans.md",
      "line": 12,
      "case": 7,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "An owner can download a ZIP archive under Settings > Export."
    },
    {
      "bucket": "literal",
      "query": "电子发票在哪里下载？",
      "path": "regional.md",
      "line": 8,
      "case": 8,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "电子发票可以在订单详情页下载。"
    },
    {
      "bucket": "paraphrase",
      "query": "I paid the bill twice. Which references should I send?",
      "path": "billing.md",
      "line": 8,
      "case": 9,
      "rank": {
        "lexical": 2,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "If two payments have settled for one invoice, send both transaction IDs to billing."
    },
    {
      "bucket": "paraphrase",
      "query": "My phone with the login app is gone. How can I get in?",
      "path": "access.md",
      "line": 4,
      "case": 10,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Use a recovery code to sign in after losing the authenticator."
    },
    {
      "bucket": "paraphrase",
      "query": "The courier marked it as arrived but I can't find my package.",
      "path": "delivery.md",
      "line": 12,
      "case": 11,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "If tracking says delivered, check the mailroom before opening a carrier claim."
    },
    {
      "bucket": "paraphrase",
      "query": "How long can I get my erased workspace back?",
      "path": "privacy.md",
      "line": 3,
      "case": 12,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Deleted workspaces remain recoverable for thirty days."
    },
    {
      "bucket": "paraphrase",
      "query": "Do I lose access as soon as I end my membership?",
      "path": "plans.md",
      "line": 4,
      "case": 13,
      "rank": {
        "lexical": 1,
        "dense": 2,
        "hybrid": 2
      },
      "excerpt": "Cancelling a subscription keeps the workspace available until the end of the paid term."
    },
    {
      "bucket": "paraphrase",
      "query": "Where does the money go if I paid with a gift voucher?",
      "path": "returns.md",
      "line": 5,
      "case": 14,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "A gift card refund goes back to the same gift card."
    },
    {
      "bucket": "paraphrase",
      "query": "How do I disconnect a previously paired unit?",
      "path": "sensors.md",
      "line": 9,
      "case": 15,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Hold the recessed button for eight seconds to clear the previous pairing."
    },
    {
      "bucket": "paraphrase",
      "query": "What photos should I take if my shipment arrived broken?",
      "path": "returns.md",
      "line": 14,
      "case": 16,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Photograph the packaging and the damaged item before sending the parcel back."
    },
    {
      "bucket": "cross",
      "query": "退款到原支付方式需要多久？",
      "path": "returns.md",
      "line": 4,
      "case": 17,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Refunds reach the original payment method within three business days."
    },
    {
      "bucket": "cross",
      "query": "忘记密码后收到的重设链接几分钟过期？",
      "path": "access.md",
      "line": 9,
      "case": 18,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "A password reset link expires in fifteen minutes."
    },
    {
      "bucket": "cross",
      "query": "设备黄灯闪三次是什么意思？",
      "path": "sensors.md",
      "line": 4,
      "case": 19,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Three amber flashes mean the sensor battery is low."
    },
    {
      "bucket": "cross",
      "query": "How do I change the company name on a Chinese electronic invoice?",
      "path": "regional.md",
      "line": 9,
      "case": 20,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "修改开票抬头需要先作废原发票。"
    },
    {
      "bucket": "cross",
      "query": "When do you dispatch a replacement after receiving the returned package?",
      "path": "regional.md",
      "line": 4,
      "case": 21,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "换货包裹入库后两个工作日内寄出新品。"
    },
    {
      "bucket": "cross",
      "query": "仓库打单之前能改收货地址吗？",
      "path": "delivery.md",
      "line": 4,
      "case": 22,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "You can edit the delivery address until the warehouse prints a shipping label."
    },
    {
      "bucket": "cross",
      "query": "扣了两次钱要提供哪些交易信息？",
      "path": "billing.md",
      "line": 8,
      "case": 23,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "If two payments have settled for one invoice, send both transaction IDs to billing."
    },
    {
      "bucket": "cross",
      "query": "取消订阅后还能继续使用到什么时候？",
      "path": "plans.md",
      "line": 4,
      "case": 24,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Cancelling a subscription keeps the workspace available until the end of the paid term."
    }
  ],
  "check": [
    {
      "bucket": "literal",
      "query": "How many times can I use a recovery code?",
      "path": "access.md",
      "line": 5,
      "case": 1,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Each code works once."
    },
    {
      "bucket": "literal",
      "query": "What does a steady blue light mean?",
      "path": "sensors.md",
      "line": 5,
      "case": 2,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "A steady blue light means the sensor has paired."
    },
    {
      "bucket": "literal",
      "query": "Are deleted conversations included in the archive?",
      "path": "plans.md",
      "line": 13,
      "case": 3,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "The archive omits deleted conversations."
    },
    {
      "bucket": "literal",
      "query": "Do I have to accept a transfer invitation?",
      "path": "transfers.md",
      "line": 4,
      "case": 4,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "The recipient must accept the transfer invitation."
    },
    {
      "bucket": "paraphrase",
      "query": "How long will an authorization stay on my credit card?",
      "path": "billing.md",
      "line": 13,
      "case": 5,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "A pending authorization drops off after five business days."
    },
    {
      "bucket": "paraphrase",
      "query": "My return slip is several weeks old. Can I still use it?",
      "path": "returns.md",
      "line": 10,
      "case": 6,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "A label expires fourteen days after issue."
    },
    {
      "bucket": "paraphrase",
      "query": "The tracking website still has no updates. How long should I wait?",
      "path": "delivery.md",
      "line": 8,
      "case": 7,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "A parcel scan can take up to 48 hours to appear in the tracking history."
    },
    {
      "bucket": "paraphrase",
      "query": "What details from my bank card should I avoid sharing?",
      "path": "billing.md",
      "line": 9,
      "case": 8,
      "rank": {
        "lexical": 1,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Never include a full card number in a ticket."
    },
    {
      "bucket": "cross",
      "query": "重发找回密码的链接之后，旧链接还有效么？",
      "path": "access.md",
      "line": 10,
      "case": 9,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "Requesting another link invalidates the previous one."
    },
    {
      "bucket": "cross",
      "query": "少买了几个账号，什么时候才会生效？",
      "path": "plans.md",
      "line": 8,
      "case": 10,
      "rank": {
        "lexical": null,
        "dense": 3,
        "hybrid": 3
      },
      "excerpt": "Seat reductions take effect on the next renewal date."
    },
    {
      "bucket": "cross",
      "query": "怎么保存发票为 PDF 并修改地址？",
      "path": "billing.md",
      "line": 18,
      "case": 11,
      "rank": {
        "lexical": 2,
        "dense": 1,
        "hybrid": 2
      },
      "excerpt": "Update the billing address before exporting the invoice as a PDF."
    },
    {
      "bucket": "cross",
      "query": "Where can I get the electronic invoice for a Chinese order?",
      "path": "regional.md",
      "line": 8,
      "case": 12,
      "rank": {
        "lexical": null,
        "dense": 1,
        "hybrid": 1
      },
      "excerpt": "电子发票可以在订单详情页下载。"
    }
  ]
};
