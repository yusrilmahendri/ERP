
"use strict";
console.log("[TIN DEBUG] JavaScript loaded");
const WIDGET_TYPES = {
    chart: {
        collection: "charts",
        field: "chart_name"
    },

    number_card: {
        collection: "number_cards",
        field: "number_card_name"
    },

    shortcut: {
        collection: "shortcuts",
        field: "shortcut_name"
    },

    card: {
        collection: "cards",
        field: "card_name"
    },

    quick_list: {
        collection: "quick_lists",
        field: "quick_list_name"
    },

    onboarding: {
        collection: "onboardings",
        field: "onboarding_name"
    },

    custom_block: {
        collection: "custom_blocks",
        field: "custom_block_name"
    }
};

const WIDGET_ROLE_POLICIES = {
    number_card: {
        "Current Stock (Kg)": [
            "Tin Warehouse Manager",
            "Tin Warehouse Staff"
        ]
    }
};


function is_widget_role_allowed(
    block,
    roles = [],
    user = "",
    normalize = value => value
) {
    const config = WIDGET_TYPES[block.type];

    if (!config) {
        return true;
    }

    const widget_name = block.data?.[config.field];

    const policies = WIDGET_ROLE_POLICIES[block.type];

    if (!policies) {
        return true;
    }

    const policy = Object.entries(policies).find(
        ([name]) =>
            normalize(name) === normalize(widget_name)
    );

    if (!policy) {
        return true;
    }

    if (user === "Administrator") {
        return true;
    }

    const allowed_roles = policy[1];

    return allowed_roles.some(
        role => roles.includes(role)
    );
}

function is_widget_allowed(
    block,
    page_data,
    normalize,
    roles,
    user = ""
) {
    const config = WIDGET_TYPES[block.type];

    // Preserve unsupported block types.
    if (!config) {
        return true;
    }

    const widget_name = block.data?.[config.field];

    if (!widget_name) {
        return false;
    }

    const allowed_widgets =
        page_data?.[config.collection]?.items;

    if (!Array.isArray(allowed_widgets)) {
        return false;
    }

    const has_widget_permission =
        allowed_widgets.some(widget => {
            return normalize(widget.label) ===
                normalize(widget_name);
        });

    if (!has_widget_permission) {
        return false;
    }

    return is_widget_role_allowed(
        block,
        roles,
        user,
        normalize
    );
}


function filter_workspace_sections(
    blocks,
    page_data,
    normalize = value => value,
    roles = [],
    user = ""
) {
    const sections = [];

    let current_section = {
        heading: null,
        widgets: []
    };

    sections.push(current_section);

    for (const block of blocks) {
        const is_heading = [
            "header",
            "paragraph"
        ].includes(block.type);

        if (is_heading) {
            current_section = {
                heading: block,
                widgets: []
            };

            sections.push(current_section);
            continue;
        }

        if (
            is_widget_allowed(
                block,
                page_data,
                normalize,
                roles,
                user
            )
        ) {
            current_section.widgets.push(block);
        }
    }

    return sections.flatMap(section => {
        if (section.widgets.length === 0) {
            return [];
        }

        return [
            ...(section.heading
                ? [section.heading]
                : []),

            ...section.widgets
        ];
    });
}


function reflow_workspace_layout(blocks) {
    return blocks.map((block, index) => {
        const result = {
            ...block,
            data: {
                ...block.data
            }
        };

        if (block.type !== "chart") {
            return result;
        }

        const previous = blocks[index - 1];
        const next = blocks[index + 1];

        const has_previous_pair =
            previous?.type === "chart" &&
            Number(previous.data?.col) === 6;

        const has_next_pair =
            next?.type === "chart" &&
            Number(next.data?.col) === 6;

        if (
            Number(block.data?.col) === 6 &&
            !has_previous_pair &&
            !has_next_pair
        ) {
            result.data.col = 12;
        }

        return result;
    });
}

if (
    typeof module !== "undefined" &&
    module.exports
) {
    module.exports = {
        is_widget_role_allowed,
        is_widget_allowed,
        filter_workspace_sections,
        reflow_workspace_layout
    };
}



function install_workspace_extension() {

    const Workspace = window.frappe?.views?.Workspace;

    console.log(
        "[TIN DEBUG] Workspace class:",
        Workspace
    );

    if (!Workspace?.prototype) {
        return false;
    }

    const prototype = Workspace.prototype;

    const patch_key = Symbol.for(
        "tin_management.workspace.patched"
    );

    if (prototype[patch_key]) {
        return true;
    }

    const original_prepare =
        prototype.prepare_editorjs;

    if (typeof original_prepare !== "function") {
        return false;
    }

    prototype.prepare_editorjs = function (...args) {

        const is_tin_workspace =
            this._page?.name === "Tin Management";

        const is_read_only =
            this.is_read_only === true;

        const can_edit =
            this.has_access !== false ||
            this._page?.is_editable !== false;

        const has_content =
            Array.isArray(this.content);

        const has_page_data =
            Array.isArray(this.page_data?.charts?.items) &&
            Array.isArray(this.page_data?.number_cards?.items) &&
            Array.isArray(this.page_data?.shortcuts?.items);

        // Debug after all variables are initialized.
        console.table({
            workspace_name: this._page?.name,
            is_tin_workspace,
            is_read_only,
            has_access: this.has_access,
            is_editable: this._page?.is_editable,
            can_edit,
            has_content,
            has_page_data
        });

        if (
            is_tin_workspace &&
            is_read_only &&
            !can_edit &&
            has_content &&
            has_page_data
        ) {
            const normalize = value =>
                frappe.utils.unescape_html(
                    __(String(value ?? ""))
                );


            const roles = Array.isArray(frappe.user_roles) ? frappe.user_roles : [];
            const user = frappe.session?.user || "";
                       console.log("[TIN DEBUG] Current User:", user);
            console.log("[TIN DEBUG] User Roles:", roles);

            const filtered =
                filter_workspace_sections(
                    this.content,
                    this.page_data,
                    normalize,
                    roles,
                    user
                );

            this.content =
                reflow_workspace_layout(filtered);

            console.log(
                "[TIN DEBUG] Layout filtered:",
                this.content
            );
        }

        return original_prepare.apply(this, args);
    };

    prototype[patch_key] = true;

    console.info(
        "[Tin Management] Workspace extension installed"
    );

    return true;
}


// Browser initialization
if (typeof window !== "undefined") {

    let attempts = 0;
    const max_attempts = 100;

    function initialize_workspace_extension() {

        if (install_workspace_extension()) {
            return;
        }

        attempts += 1;

        if (attempts >= max_attempts) {
            console.warn(
                "[Tin Management] Workspace class not available"
            );

            return;
        }

        setTimeout(
            initialize_workspace_extension,
            150
        );
    }

    initialize_workspace_extension();
}
