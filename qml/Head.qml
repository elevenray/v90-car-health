// The top of a page: a sentence, a second line, and the score at the right.
import QtQuick 2.0

Item {
    property var page
    property string title
    property string second
    height: 96

    Text {
        id: number
        objectName: "score"
        anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
        text: page.result.score === null ? "–" : page.result.score
        color: page.tint(page.level); font.pixelSize: 96
    }
    Column {
        anchors.left: parent.left; anchors.right: number.left; anchors.rightMargin: 16
        anchors.verticalCenter: parent.verticalCenter
        spacing: 4
        Text { objectName: "title"; width: parent.width; text: title; elide: Text.ElideRight; color: "#f3f8f6"; font.pixelSize: 36 }
        Text { width: parent.width; visible: second !== ""; text: second; elide: Text.ElideRight; color: "#a9c6c6"; font.pixelSize: 24 }
    }
}
