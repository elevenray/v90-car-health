// One line: a name at the left, a value at the right, a rule below.
import QtQuick 2.0

Item {
    id: entry
    property string name
    property string value
    property color nameColor: "#f3f8f6"
    property color valueColor: "#f3f8f6"
    property int pixels: 24
    height: 56

    Text {
        anchors.left: parent.left; anchors.right: worth.left; anchors.rightMargin: 14; anchors.verticalCenter: parent.verticalCenter
        text: entry.name; textFormat: Text.PlainText; elide: Text.ElideRight
        color: entry.nameColor; font.pixelSize: entry.pixels
    }
    Text {
        id: worth
        anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
        text: entry.value; textFormat: Text.PlainText
        color: entry.valueColor; font.pixelSize: entry.pixels
    }
    Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: "#2b5d63" }
}
