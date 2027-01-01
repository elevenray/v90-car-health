import QtQuick 2.0

Scroll {
    id: tab
    property var page
    property bool scored: page.result.score !== null

    Head { width: tab.width; page: tab.page; title: tab.scored ? "Why the score is " + tab.page.result.score : "No score without engine data"; second: "" }
    Column {
        width: tab.width; visible: tab.scored
        Entry { width: tab.width; name: "Starting score"; value: "100" }
        Repeater { model: tab.page.result.issues; Entry { width: tab.width; name: modelData.brief; value: "−" + modelData.points; valueColor: tab.page.tint("warn") } }
        Entry { width: tab.width; visible: tab.page.result.issues.length === 0; name: "Nothing taken off"; value: "0" }
    }
    Column {
        width: tab.width; spacing: 6; visible: tab.page.result.unchecked.length > 0
        Item { width: 1; height: 8 }
        Words { text: "Not checked"; font.pixelSize: 28 }
        Words { objectName: "unchecked"; text: tab.page.result.unchecked.join(", ") }
        Words { text: "These never count as healthy." + (tab.scored ? " A basic adapter can't read most of them on this car." : " Most of them need the adapter."); color: "#a9c6c6" }
        Words { visible: tab.page.real && tab.page.partsState === 1; text: "For the doors, open Log, then What this car gives."; color: "#a9c6c6" }
    }
}
