import QtQuick 2.0
import "Health.js" as Health

Item {
    id: tab
    property var page

    Head { id: head; width: parent.width; page: tab.page; title: tab.page.headline; second: tab.page.subline }
    Car { id: car; page: tab.page; anchors.horizontalCenter: parent.horizontalCenter; y: head.height + 2; onBay: tab.page.tab = 1 }
    Grid {
        id: systems
        columns: 2; columnSpacing: 28
        y: car.y + car.height
        Repeater {
            model: tab.page.systems
            Item {
                width: (tab.width - 28) / 2; height: 50
                Entry {
                    anchors.fill: parent; pixels: 22
                    name: modelData.name; value: Health.stateText(modelData.name, modelData.state)
                    valueColor: tab.page.tint(modelData.state)
                }
                // over the line, not around it: on the unit an item inside a MouseArea can stop its touches
                MouseArea {
                    objectName: "system " + modelData.name
                    anchors.fill: parent
                    onClicked: tab.page.tab = modelData.state === "warn" || modelData.state === "bad" ? 1 : 2
                }
            }
        }
    }
    Rectangle {
        property bool live: tab.page.result.scanned && !tab.page.busy
        width: parent.width; height: 72; radius: 14
        anchors.bottom: parent.bottom; anchors.bottomMargin: 14
        color: !live ? "#17474d" : press.pressed ? "#c95f2e" : "#ff7a3d"
        Text {
            objectName: "scanText"
            anchors.centerIn: parent
            text: tab.page.busy ? "Reading the car…" : tab.page.result.scanned ? "Scan again" : "Adapter not connected"
            color: parent.live ? "#231005" : "#a9c6c6"; font.pixelSize: 28
        }
        MouseArea { id: press; objectName: "scan"; anchors.fill: parent; onClicked: if (parent.live) tab.page.scan() }
    }
}
