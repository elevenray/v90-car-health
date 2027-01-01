// "What this car gives": each source, its state, what it is taken to mean, and its raw numbers.
import QtQuick 2.0

Scroll {
    id: tab
    property var page

    Words { text: "What this car gives"; font.pixelSize: 36 }
    Repeater {
        model: tab.page.sources
        Column {
            width: tab.width; spacing: 6
            Entry { objectName: "source " + modelData.name; width: parent.width; name: modelData.name; value: modelData.says; valueColor: tab.page.tint(modelData.says === "Works" ? "ok" : "off") }
            Words { text: modelData.value }
            Words { visible: modelData.raw !== ""; text: "Raw: " + modelData.raw; color: "#a9c6c6"; font.pixelSize: 20 }
        }
    }
    Words { color: "#a9c6c6"; text: "Which number is which corner is not confirmed on this car." }
    Column {
        width: tab.width; spacing: 10
        Words { text: "Doors when shut"; font.pixelSize: 28 }
        Words { text: "The car does not say which number means shut. Shut every door, window, the tailgate and the roof, check them yourself, then tap the button. Anything left open would later show as closed." }
        Button { objectName: "allShut"; width: 320; label: "All is shut now"; live: tab.page.partsState > 0; onTapped: tab.page.allShut() }
        Words { objectName: "shutSays"; visible: text !== ""; text: tab.page.shutSays }
    }
}
