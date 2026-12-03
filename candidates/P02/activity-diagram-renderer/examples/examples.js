'use strict';
// Offline mirror of the 12 JSON example files, in menu order.
const examples = [
  {
    "name": "01 · 循序與活動終止",
    "pa": "i1 . i2 . i3 . ◉",
    "defs": {
      "i1": "Receive order",
      "i2": "Validate payment",
      "i3": "Ship product"
    }
  },
  {
    "name": "02 · Decision / Merge",
    "pa": "i1 . (((i2 . C) alt [valid, invalid] (i3 . C)) >> (i4 . ◉))",
    "defs": {
      "i1": "Check order",
      "i2": "Approve order",
      "i3": "Reject order",
      "i4": "Notify customer"
    }
  },
  {
    "name": "03 · 平行與同步",
    "pa": "i1 . (((i2 . C) par (i3 . C)) >> (i4 . ◉))",
    "defs": {
      "i1": "Receive order",
      "i2": "Verify payment",
      "i3": "Prepare package",
      "i4": "Dispatch order"
    }
  },
  {
    "name": "04 · Fork / Join 條件",
    "pa": "i1 . (fork(i2 . C, i3 . C, i4 . C) >> join[allReady] >> (i5 . ◉))",
    "defs": {
      "i1": "Start processing",
      "i2": "Check stock",
      "i3": "Check address",
      "i4": "Check payment",
      "i5": "Confirm order"
    }
  },
  {
    "name": "05 · Swimlanes",
    "pa": "([swimlanes[\"Customer\",\"Sales\",\"Warehouse\"]]:\n ([inlane[\"Customer\"]]: i1 . C) >>\n ([inlane[\"Sales\"]]: i2 . C) >>\n ([inlane[\"Warehouse\"]]: i3 . ◉)\n)",
    "defs": {
      "i1": "Submit order",
      "i2": "Verify order",
      "i3": "Ship order"
    }
  },
  {
    "name": "06 · Loop",
    "pa": "i1 . ((loop[retryNeeded]: i2 . i3 . C) >> (i4 . ◉))",
    "defs": {
      "i1": "Start verification",
      "i2": "Request update",
      "i3": "Verify result",
      "i4": "Finish"
    }
  },
  {
    "name": "07 · Object node / Pins",
    "pa": "i1 . i2 . i3 . ◉",
    "defs": {
      "i1": {
        "label": "Create order",
        "outputs": [
          "Order"
        ]
      },
      "i2": {
        "kind": "object",
        "label": "Order"
      },
      "i3": {
        "label": "Validate order",
        "inputs": [
          "Order"
        ]
      }
    }
  },
  {
    "name": "08 · Interruptible region",
    "pa": "([interrupt[i3: i4 . 0]]: i1 . i2 . ◉)",
    "defs": {
      "i1": "Process order",
      "i2": "Pack order",
      "i3": "Cancel request",
      "i4": "Cancel order"
    }
  },
  {
    "name": "09 · Accept event",
    "pa": "([accept[i2: i3 . 0]]: i1 . ◉)",
    "defs": {
      "i1": "Monitor process",
      "i2": "Update received",
      "i3": "Record update"
    }
  },
  {
    "name": "10 · Exception handler",
    "pa": "([catch[\"Invalid order\": i2 . 0]]: i1 . C) >> (i3 . ◉)",
    "defs": {
      "i1": "Validate order",
      "i2": "Record failure",
      "i3": "Confirm order"
    }
  },
  {
    "name": "11 · 特殊 Action / Flow Final",
    "pa": "i1 . (ref VerifyOrder >> (i2 . 0))",
    "defs": {
      "i1": {
        "kind": "accept",
        "label": "Order received"
      },
      "i2": {
        "kind": "send",
        "label": "Send confirmation"
      }
    }
  },
  {
    "name": "12 · Named object swimlanes",
    "pa": "([swimlanes[\"Roles\":object]]: i1 . i2 . ◉)",
    "defs": {
      "i1": {
        "label": "Place request",
        "lane": "Client"
      },
      "i2": {
        "label": "Fulfil request",
        "lane": "Service"
      }
    }
  }
];
