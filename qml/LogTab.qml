import QtQuick 2.0

Scroll {
    id: tab
    property var page

    Column {
        width: tab.width
        Words { text: "Car log"; font.pixelSize: 36 }
        Repeater { model: tab.page.log; Entry { width: tab.width; name: modelData[0]; value: modelData[1]; valueColor: "#a9c6c6" } }
        Words { visible: tab.page.real; text: "The app does not record events yet."; color: "#a9c6c6" }
    }
    Column {
        width: tab.width
        Item { width: 1; height: 10 }
        Words { text: "Right now"; font.pixelSize: 28 }
        Repeater { model: tab.page.now; Entry { width: tab.width; name: modelData[0]; value: modelData[1] } }
    }
    Button { objectName: "gives"; visible: tab.page.real; width: 400; label: "What this car gives"; onTapped: tab.page.tab = 4 }
}
