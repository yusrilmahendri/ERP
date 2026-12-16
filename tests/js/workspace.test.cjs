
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
