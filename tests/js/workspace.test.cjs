
const assert = require("node:assert/strict");

const {
    filter_workspace_sections,
    reflow_workspace_layout
} = require(
    "../../tin_management/public/js/workspace.js"
);

const blocks = [
    {
        type: "header",
        data: {
            text: "Weight Management",
            col: 12
        }
    },
    {
        type: "shortcut",
        data: {
            shortcut_name: "Tin Weight Record",
            col: 12
        }
    },
    {
        type: "header",
        data: {
            text: "Stock Transactions",
            col: 12
        }
    },
    {
        type: "shortcut",
        data: {
            shortcut_name: "Purchase Receipt",
            col: 6
        }
    },
    {
        type: "shortcut",
        data: {
            shortcut_name: "Delivery Note",
            col: 6
        }
    }
];

const operator_data = {
    shortcuts: {
        items: [
            { label: "Tin Weight Record" }
        ]
    }
};

const original = JSON.stringify(blocks);

const operator_result =
    filter_workspace_sections(
        blocks,
        operator_data
    );

assert.equal(operator_result.length, 2);

assert.equal(
    operator_result[0].data.text,
    "Weight Management"
);

assert.equal(
    operator_result[1].data.shortcut_name,
    "Tin Weight Record"
);

console.log(
    "PASS: Unauthorized widgets removed"
);

console.log(
    "PASS: Empty section removed"
);

const admin_data = {
    shortcuts: {
        items: [
            { label: "Tin Weight Record" },
            { label: "Purchase Receipt" },
            { label: "Delivery Note" }
        ]
    }
};

const admin_result =
    filter_workspace_sections(
        blocks,
        admin_data
    );

assert.equal(admin_result.length, 5);

console.log(
    "PASS: Administrator layout preserved"
);

assert.equal(
    JSON.stringify(blocks),
    original
);

console.log(
    "PASS: Original layout preserved"
);

const chart_blocks = [
    {
        type: "chart",
        data: {
            chart_name: "Test Chart",
            col: 6
        }
    }
];

const reflow_result =
    reflow_workspace_layout(chart_blocks);

assert.equal(
    reflow_result[0].data.col,
    12
);

assert.equal(
    chart_blocks[0].data.col,
    6
);

console.log(
    "PASS: Dynamic chart reflow"
);

console.log(
    "PASS: All workspace tests completed"
);

const {
    is_widget_role_allowed,
    is_widget_allowed
} = require(
    "../../tin_management/public/js/workspace.js"
);

const stock_card = {
    type: "number_card",
    data: {
        number_card_name: "Current Stock (Kg)",
        col: 4
    }
};

const stock_page_data = {
    number_cards: {
        items: [
            { label: "Current Stock (Kg)" }
        ]
    }
};

const identity = value => value;

// Test 1: Warehouse Manager
assert.equal(
    is_widget_role_allowed(
        stock_card,
        ["Tin Warehouse Manager"]
    ),
    true
);

console.log("PASS: Warehouse Manager allowed");

// Test 2: Warehouse Staff
assert.equal(
    is_widget_role_allowed(
        stock_card,
        ["Tin Warehouse Staff"]
    ),
    true
);

console.log("PASS: Warehouse Staff allowed");

// Test 3: Purchase Staff
assert.equal(
    is_widget_role_allowed(
        stock_card,
        ["Tin Purchase Staff"]
    ),
    false
);

console.log("PASS: Purchase Staff restricted");

// Test 4: Administrator
assert.equal(
    is_widget_role_allowed(
        stock_card,
        [],
        "Administrator"
    ),
    true
);

console.log("PASS: Administrator allowed");

// Test 5: Missing Role
assert.equal(
    is_widget_role_allowed(stock_card),
    false
);

console.log("PASS: Missing role restricted");

// Test 6: Existing permission preserved
assert.equal(
    is_widget_allowed(
        stock_card,
        { number_cards: { items: [] } },
        identity,
        ["Tin Warehouse Manager"]
    ),
    false
);

console.log("PASS: Existing permission preserved");

// Test 7: Combined permission
assert.equal(
    is_widget_allowed(
        stock_card,
        stock_page_data,
        identity,
        ["Tin Warehouse Staff"]
    ),
    true
);

console.log("PASS: Combined permission allowed");

// Test 8: Unauthorized role integration
assert.equal(
    is_widget_allowed(
        stock_card,
        stock_page_data,
        identity,
        ["Tin Purchase Staff"]
    ),
    false
);

console.log("PASS: Unauthorized widget restricted");

// Test 9: Widget without policy
assert.equal(
    is_widget_role_allowed(
        {
            type: "number_card",
            data: {
                number_card_name: "Total Weighing Records"
            }
        },
        ["Tin Purchase Staff"]
    ),
    true
);

console.log("PASS: Unrestricted widget preserved");

// Test 10: Empty section filtering
const restricted_section = [
    {
        type: "header",
        data: { text: "Stock Overview", col: 12 }
    },
    stock_card
];

assert.deepEqual(
    filter_workspace_sections(
        restricted_section,
        stock_page_data,
        identity,
        ["Tin Purchase Staff"]
    ),
    []
);

console.log("PASS: Restricted section removed");

console.log("PASS: All Widget Role Policy tests completed");
