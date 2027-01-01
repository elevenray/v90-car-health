import QtQuick 2.0

Scroll {
    id: tab
    property var page

    Repeater { model: tab.page.result.issues; Issue { width: tab.width; page: tab.page; issue: modelData } }
    // said beside a low tire too: without the adapter an empty list says nothing about the engine
    Column {
        width: tab.width; spacing: 8
        visible: tab.page.result.issues.length === 0 || !tab.page.result.scanned
        Words { text: tab.page.result.scanned ? "No issues found" : "Fault codes not read"; font.pixelSize: 36 }
        Words {
            color: "#a9c6c6"
            text: tab.page.result.scanned ? "This covers only the systems that were checked."
                : "The car screen alone can show tires, doors and fuel. Fault codes need the adapter."
        }
    }
}
