// A line of a list, with its mark.
import QtQuick 2.0

Item {
    property string mark
    property alias text: words.text
    height: words.height
    Text { x: 4; text: mark; color: "#f3f8f6"; font.pixelSize: 24 }
    Words { id: words; x: 36; width: parent.width - 36 }
}
