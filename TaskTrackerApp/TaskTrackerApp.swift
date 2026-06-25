import SwiftUI

@main
struct TaskTrackerApp: App {
    @StateObject private var taskManager = TaskManager()

    var body: some Scene {
        WindowGroup {
            TabView {
                TaskListView()
                    .tabItem {
                        Label("Tasks", systemImage: "checklist")
                    }

                DailyLogView()
                    .tabItem {
                        Label("Daily Log", systemImage: "checkmark.square")
                    }

                DashboardView()
                    .tabItem {
                        Label("Dashboard", systemImage: "chart.bar")
                    }
            }
            .environmentObject(taskManager)
        }
    }
}
