// V90 Car Health. The unit has Qt 5.1: QtQuick 2.0 and ES5 JavaScript only, no QtQuick.Controls.
// The window covers the whole screen and is see-through; the kit's host/tile.cpp says which part of it is ours.
// The layout and colours are those of docs/prototype.html, not the unit's own black: that is the look this app was planned with.
// Health.js and Samples.js are copies of the files in src/, made by the Makefile.
import QtQuick 2.0
import "Health.js" as Health
import "Samples.js" as Samples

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
    signal allShut()                        // the owner says that all doors, windows and the roof are shut: host/page.def

    // what the program has read from the car: host/app.c. -1 and "" are not known
    property int tire1: -1
    property int tire2: -1
    property int tire3: -1
    property int tire4: -1
    property int partsState: 0              // 0 the car gives no doors, 1 it is not known how they look when shut, 2 known
    property int partsSeen: 0
    property int partsOpen: 0
    property int range: -1
    property int fuelLast: -1
    property int fuelAverage: -1
    property string tiresSays: "Waiting"
    property string doorsSays: "Waiting"
    property string rangeSays: "Waiting"
    property string fuelSays: "Waiting"
    property string tiresRaw: ""
    property string doorsRaw: ""
    property string rangeRaw: ""
    property string fuelRaw: ""
    property string shutSays: ""

    // The unit's climate controls begin at 912, and its status bar ends at 56: docs/FACTS.md. The unit gives a place between them.
    // Should it ever give a larger one, the page still draws nothing and takes no touch there.
    property int roomTop: Math.max(placeY, 56)
    property int roomHeight: Math.max(0, Math.min(placeY + placeHeight, 912) - roomTop)

    // The car's own values and the samples are never mixed: -1 is the car, and all it does not give says "Not checked"
    property int scenario: -1
    property bool real: scenario < 0
    property var sample: Samples.SAMPLES[Math.max(0, scenario)]
    property var car: ({ tires: [tire1, tire2, tire3, tire4], seen: partsSeen, open: partsOpen, range: range, fuelLast: fuelLast, fuelAverage: fuelAverage })
    property var result: Health.assess(real ? Health.fromCar(car) : sample.reading)
    property var log: real ? [] : sample.log
    property var now: real ? Health.nowLines(car) : sample.now
    property var sources: [
        { name: "Tires", says: tiresSays, raw: tiresRaw, value: Health.tiresText(Health.assess(Health.fromCar(car)).tires) },
        { name: "Doors", says: doorsSays, raw: doorsRaw, value: partsState === 1 ? "Not checked until you save them shut, below" : Health.partsText(Health.openParts(partsSeen, partsOpen, 0, 5)) },
        { name: "Range", says: rangeSays, raw: rangeRaw, value: Health.rangeText(range) },
        { name: "Fuel use", says: fuelSays, raw: fuelRaw, value: "Latest: " + Health.mpg(fuelLast) + ". Average: " + Health.mpg(fuelAverage) }
    ]
    property string level: Health.level(result)
    property string headline: Health.headline(result)
    property string subline: Health.subline(result)
    property var systems: {
        var list = []
        for (var name in result.systems) list.push({ name: name, state: result.systems[name] })
        return list
    }
    property string bay: {                  // the engine bay: the worst of what is under the bonnet
        var s = result.systems, all = [s.Engine, s.Ignition, s.Battery]
        return all.indexOf("bad") >= 0 ? "bad" : all.indexOf("warn") >= 0 ? "warn" : all.indexOf("off") >= 0 ? "off" : "ok"
    }

    property int tab: 0                     // 4 is "What this car gives", behind Log
    property bool busy: false
    function scan() { busy = true; reading.restart() }
    function evidence(id) {
        if (!real) return sample.evidence[id] || []
        var t = /^tire(\d)$/.exec(id)
        return t ? [["Now", result.tires[t[1]].psi + " psi"]] : []
    }
    function tint(state) { return state === "bad" ? "#ff5a5f" : state === "warn" ? "#ff7a3d" : state === "ok" ? "#7fe0b2" : "#7d9b9d" }
    function nextSample() { busy = false; reading.stop(); scenario = scenario + 1 < Samples.SAMPLES.length ? scenario + 1 : -1 }
    Timer { id: reading; interval: 1400; onTriggered: root.busy = false }

    // the open tile's banner
    Rectangle {
        x: root.placeX; y: root.placeY - root.banner
        width: root.placeWidth; height: root.banner
        visible: root.banner > 0
        color: "#051a1d"
        Rectangle { width: parent.width; height: 1; color: "#2b5d63" }
        Image { id: logo; x: 32; anchors.verticalCenter: parent.verticalCenter; source: "logo.png" }
        Text {
            anchors.left: logo.right; anchors.leftMargin: 26; anchors.verticalCenter: logo.verticalCenter
            text: "V90 Car Health"; color: "#f3f8f6"; font.pixelSize: 36
        }
    }

    Rectangle {
        x: root.placeX; y: root.roomTop
        width: root.placeWidth; height: root.roomHeight
        color: "#08262a"
        clip: true

        // the open tile: the one look
        Item {
            objectName: "tile"
            visible: !root.full
            anchors.fill: parent
            Head { id: glance; x: 28; y: 22; width: parent.width - 56; page: root; title: root.headline; second: root.subline }
            Column {
                x: 28; anchors.top: glance.bottom; anchors.topMargin: 14; width: parent.width - 56
                Entry {
                    width: parent.width
                    property var found: root.result.issues
                    name: found.length ? found[0].name : root.result.scanned ? "No issues in what was checked" : "Fault codes not read"
                    value: found.length > 1 ? "+" + (found.length - 1) : ""
                    nameColor: found.length ? root.tint(found[0].level) : "#a9c6c6"
                }
                Entry { width: parent.width; name: "Tires"; value: Health.stateText("Tires", root.result.systems.Tires); valueColor: root.tint(root.result.systems.Tires) }
                Entry { width: parent.width; name: "Doors"; value: Health.stateText("Doors", root.result.systems.Doors); valueColor: root.tint(root.result.systems.Doors) }
            }
            Button {
                objectName: "fullScreen"
                x: parent.width - width - 24; y: parent.height - height - 10
                width: 84
                picture: "pics/full.png"
                onTapped: root.wantsFullScreen()
            }
        }

        // the full screen: four tabs
        Item {
            visible: root.full
            anchors.fill: parent
            Item {
                id: bar
                x: 28; width: parent.width - 56; height: 56
                Text { anchors.verticalCenter: parent.verticalCenter; text: "V90 Cross Country"; color: "#f3f8f6"; font.pixelSize: 22 }
                Text {
                    anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
                    text: root.result.scanned ? "Adapter connected" : "No adapter"; color: root.tint(root.result.scanned ? "ok" : "off"); font.pixelSize: 22
                }
                Rectangle {
                    anchors.centerIn: parent; width: 280; height: 44; radius: 22; color: "#17474d"
                    Text { objectName: "sampleName"; anchors.centerIn: parent; text: root.real ? "Your car · tap for samples" : "Sample data: " + root.sample.name; color: "#f3f8f6"; font.pixelSize: 20 }
                }
                MouseArea { objectName: "nextSample"; anchors.centerIn: parent; width: 280; height: 56; onClicked: root.nextSample() }
            }
            Item {
                id: room
                x: 28; width: parent.width - 56
                anchors.top: bar.bottom; anchors.bottom: tabs.top
                HealthTab { anchors.fill: parent; page: root; visible: root.tab === 0 }
                IssuesTab { id: issuesTab; anchors.fill: parent; anchors.topMargin: 10; page: root; visible: root.tab === 1 }
                ScoreTab { id: scoreTab; anchors.fill: parent; page: root; visible: root.tab === 2 }
                LogTab { id: logTab; anchors.fill: parent; anchors.topMargin: 10; page: root; visible: root.tab === 3 }
                GivesTab { id: givesTab; anchors.fill: parent; anchors.topMargin: 10; page: root; visible: root.tab === 4 }
            }
            Rectangle {
                id: tabs
                anchors.bottom: parent.bottom
                width: parent.width; height: 80
                color: "#051a1d"
                Repeater {
                    model: ["Health", "Issues", "Score", "Log"]
                    Item {
                        x: index * tabs.width / 4; width: tabs.width / 4; height: tabs.height
                        property bool here: root.tab === index || root.tab === 4 && index === 3
                        Rectangle { visible: parent.here; width: parent.width; height: 5; color: "#ff7a3d" }
                        Text { anchors.centerIn: parent; text: modelData; color: parent.here || touch.pressed ? "#f3f8f6" : "#a9c6c6"; font.pixelSize: 26 }
                        MouseArea { id: touch; objectName: "tab " + modelData; anchors.fill: parent; onClicked: root.tab = index }
                    }
                }
            }
        }
    }
    function toTop() { issuesTab.toTop(); scoreTab.toTop(); logTab.toTop(); givesTab.toTop() }
    onTabChanged: toTop()
    onScenarioChanged: toTop()
    onFullChanged: if (!full) { busy = false; reading.stop(); scenario = -1 }       // the tile is always about the car
}
