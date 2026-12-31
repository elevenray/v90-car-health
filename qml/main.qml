// SPDX-License-Identifier: MIT
// V90 Car Health. The unit has Qt 5.1: QtQuick 2.0 and ES5 JavaScript only, no QtQuick.Controls.
// The window covers the whole screen and is see-through; the kit's host/tile.cpp says which part of it is ours.
// How it looks: kit/docs/design.md.
import QtQuick 2.0

Item {
    id: root
    width: 768
    height: 1024

    // set by the host
    property int placeX: 0
    property int placeY: 0
    property int placeWidth: 0
    property int placeHeight: 0
    property int banner: 0                  // the height above the place where the unit takes the touches: room for a title
    property int full: 0
    signal wantsFullScreen()

    Rectangle {
        x: root.placeX; y: root.placeY - root.banner
        width: root.placeWidth; height: root.banner
        visible: root.banner > 0
        // as the unit's own tiles: fine lines under a light edge
        gradient: Gradient { GradientStop { position: 0; color: "#1b1b1b" } GradientStop { position: 0.6; color: "#0a0a0a" } }
        Image { anchors.fill: parent; source: "pics/shade.png"; fillMode: Image.Tile }
        Rectangle { width: parent.width; height: 1; color: "#3d3d3d" }
        Image { id: logo; x: 32; anchors.verticalCenter: parent.verticalCenter; source: "logo.png" }
        Text {
            anchors.left: logo.right; anchors.leftMargin: 26; anchors.verticalCenter: logo.verticalCenter
            text: "V90 Car Health"; color: "#ffffff"; font.pixelSize: 36
        }
    }

    Rectangle {
        x: root.placeX; y: root.placeY
        width: root.placeWidth; height: root.placeHeight
        color: "#000000"
        clip: true
        Image { anchors.fill: parent; source: "pics/lines.png"; fillMode: Image.Tile; smooth: false }

        // No source is read yet, so nothing here may look healthy
        Text {
            id: state
            objectName: "state"
            anchors.horizontalCenter: parent.horizontalCenter
            y: root.full ? 200 : 60
            text: "Not checked"
            color: "#ffffff"
            font.pixelSize: 72
        }
        Text {
            objectName: "why"
            anchors.horizontalCenter: parent.horizontalCenter
            y: Math.round(state.y + state.height + 16)
            width: parent.width - 64
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            text: "This version does not read the car yet."
            color: "#b4b4b4"
            font.pixelSize: 32
        }
        Button {
            objectName: "fullScreen"
            x: parent.width - width - 24; y: parent.height - height - 16
            width: 84
            visible: !root.full
            picture: "pics/full.png"
            onTapped: root.wantsFullScreen()
        }
    }
}
