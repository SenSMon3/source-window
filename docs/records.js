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
  ]
};
