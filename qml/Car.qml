// The car from above: the engine bay in the colour of its state, and the four tires. The drawing is icons/src/car.svg, our own.
import QtQuick 2.0

Item {
    id: car
    property var page
    signal bay()
    width: 440; height: 280
    property real k: 0.7                    // the drawing's units to dots

    Repeater {
        model: page.result.tires
        Item {
            property bool atRight: index % 2 === 1
            property color mark: modelData.low ? page.tint("warn") : "#f3f8f6"
            x: 80 + Math.round((atRight ? 272 : 102) * car.k); y: Math.round((index < 2 ? 72 : 276) * car.k)
            width: 18; height: 43
            Rectangle { anchors.fill: parent; radius: 5; color: modelData.low ? page.tint("warn") : "#04161a" }
            Column {
                x: parent.atRight ? 28 : -10 - width
                anchors.verticalCenter: parent.verticalCenter
                width: 90
                Text { objectName: "tire" + index; width: parent.width; horizontalAlignment: atRight ? Text.AlignLeft : Text.AlignRight
                    text: modelData.psi === null ? "–" : modelData.psi; color: mark; font.pixelSize: 32 }
                Text { width: parent.width; horizontalAlignment: atRight ? Text.AlignLeft : Text.AlignRight
                    text: "psi"; color: "#a9c6c6"; font.pixelSize: 20 }
            }
        }
    }
    Image { x: 80; width: 280; height: 280; source: "pics/car.png" }
    Rectangle {
        x: 80 + 112; y: 28; width: 56; height: 50; radius: 10
        color: page.tint(page.bay)
        Image { anchors.centerIn: parent; source: "pics/engine.png" }
    }
    MouseArea { objectName: "bay"; x: 80 + 84; y: 0; width: 112; height: 96; onClicked: car.bay() }
}
