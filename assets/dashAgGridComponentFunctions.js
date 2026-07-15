var dagcomponentfuncs = window.dashAgGridComponentFunctions = window.dashAgGridComponentFunctions || {};

dagcomponentfuncs.StatusToggle = function (props) {
    const isActive = props.value === "Active";
    const btnClass = isActive ? "ag-status-btn btn-active" : "ag-status-btn btn-deactivated";
    const text = isActive ? "Active" : "Deactivated";
    
    return window.React.createElement(
        'button',
        {
            className: btnClass,
            onClick: () => {
                const newStatus = isActive ? "Suspended" : "Active";
                
                // Optimistically update the frontend instantly
                const today = new Date();
                const yyyy = today.getFullYear();
                const mm = String(today.getMonth() + 1).padStart(2, '0');
                const dd = String(today.getDate()).padStart(2, '0');
                const dateString = `${yyyy}-${mm}-${dd}`;
                
                // Set the deactivation date cell instantly
                props.node.setDataValue("license_deactivation_date", newStatus === "Suspended" ? dateString : "-");
                
                // Update the status cell (this triggers backend sync)
                props.node.setDataValue(props.column.colId, newStatus);
            }
        },
        text
    );
};
