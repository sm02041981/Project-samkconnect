import Foundation

enum TaskCategory: String, CaseIterable, Identifiable, Codable {
    case health = "Health"
    case lifestyle = "Lifestyle"
    case career = "Career"
    case education = "Education"
    case loveLife = "Love-Life"
    case family = "Family"

    var id: String { self.rawValue }

    var icon: String {
        switch self {
        case .health: return "figure.walk"
        case .lifestyle: return "star"
        case .career: return "briefcase"
        case .education: return "book"
        case .loveLife: return "heart"
        case .family: return "person.3"
        }
    }
}

struct Subtask: Identifiable, Codable, Equatable {
    var id = UUID()
    var taskId: UUID
    var title: String
    var dueDate: Date?
    var reminder: Date?
    var isDone: Bool = false
}

struct AppTask: Identifiable, Codable, Equatable {
    var id = UUID()
    var title: String
    var category: TaskCategory
    var dueDate: Date?
    var reminder: Date?
    var isDone: Bool = false
    var subtasks: [Subtask] = []
}

struct DailyLog: Identifiable, Codable {
    var id = UUID()
    var date: Date
    var completedTasksCount: Int
    var totalTasksCount: Int

    var completionRate: Double {
        totalTasksCount == 0 ? 0 : Double(completedTasksCount) / Double(totalTasksCount)
    }
}

class TaskManager: ObservableObject {
    @Published var tasks: [AppTask] = []
    @Published var dailyLogs: [DailyLog] = []

    init() {
        // Sample data for preview and initial state
        tasks = [
            AppTask(title: "Morning Workout", category: .health, dueDate: Date(), isDone: false, subtasks: [
                Subtask(taskId: UUID(), title: "Pushups"),
                Subtask(taskId: UUID(), title: "Running")
            ]),
            AppTask(title: "Finish Report", category: .career, dueDate: Date().addingTimeInterval(86400), isDone: false)
        ]

        // Sample Logs
        dailyLogs = [
            DailyLog(date: Calendar.current.date(byAdding: .day, value: -1, to: Date()) ?? Date(), completedTasksCount: 3, totalTasksCount: 5),
            DailyLog(date: Calendar.current.date(byAdding: .day, value: -2, to: Date()) ?? Date(), completedTasksCount: 4, totalTasksCount: 4)
        ]
    }

    func addTask(_ task: AppTask) {
        tasks.append(task)
    }

    func updateTask(_ task: AppTask) {
        if let index = tasks.firstIndex(where: { $0.id == task.id }) {
            tasks[index] = task
        }
    }

    func deleteTask(at offsets: IndexSet) {
        tasks.remove(atOffsets: offsets)
    }

    func logDailyCompletion() {
        let completed = tasks.filter { $0.isDone }.count
        let total = tasks.count

        let newLog = DailyLog(date: Date(), completedTasksCount: completed, totalTasksCount: total)
        dailyLogs.append(newLog)
    }

    // Insights Logic
    var overallCompletionRate: Double {
        let total = tasks.count
        let completed = tasks.filter { $0.isDone }.count
        return total == 0 ? 0 : Double(completed) / Double(total)
    }

    func completionRate(for category: TaskCategory) -> Double {
        let categoryTasks = tasks.filter { $0.category == category }
        let total = categoryTasks.count
        let completed = categoryTasks.filter { $0.isDone }.count
        return total == 0 ? 0 : Double(completed) / Double(total)
    }
}
