// A page that may be longer than its room, with a bar that says how far it is.
import QtQuick 2.0

Item {
    id: scroll
    default property alias content: column.children
    property int gap: 16
    function toTop() { view.contentY = 0 }

    Flickable {
        id: view
        objectName: "scroll"
        anchors.fill: parent
        contentWidth: width
        contentHeight: column.height + 24
        boundsBehavior: Flickable.StopAtBounds
        clip: true
        Column { id: column; width: parent.width; spacing: scroll.gap }
    }
    Rectangle {
        visible: view.contentHeight > view.height
        x: parent.width + 14
        y: Math.round(view.contentY / view.contentHeight * parent.height)
        width: 4; height: Math.round(view.height / view.contentHeight * parent.height)
        color: "#7d9b9d"
    }
}
