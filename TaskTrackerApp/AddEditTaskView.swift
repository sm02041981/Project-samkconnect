import SwiftUI

struct AddEditTaskView: View {
    @Environment(\.presentationMode) var presentationMode
    @EnvironmentObject var taskManager: TaskManager

    var taskToEdit: AppTask?

    @State private var title: String = ""
    @State private var category: TaskCategory = .lifestyle
    @State private var hasDueDate: Bool = false
    @State private var dueDate: Date = Date()
    @State private var hasReminder: Bool = false
    @State private var reminder: Date = Date()

    @State private var subtasks: [Subtask] = []
    @State private var newSubtaskTitle: String = ""

    init(taskToEdit: AppTask? = nil) {
        self.taskToEdit = taskToEdit

        if let task = taskToEdit {
            _title = State(initialValue: task.title)
            _category = State(initialValue: task.category)
            _hasDueDate = State(initialValue: task.dueDate != nil)
            _dueDate = State(initialValue: task.dueDate ?? Date())
            _hasReminder = State(initialValue: task.reminder != nil)
            _reminder = State(initialValue: task.reminder ?? Date())
            _subtasks = State(initialValue: task.subtasks)
        }
    }

    var body: some View {
        NavigationView {
            Form {
                Section(header: Text("Task Details")) {
                    TextField("Task Title", text: $title)

                    Picker("Category", selection: $category) {
                        ForEach(TaskCategory.allCases) { cat in
                            HStack {
                                Image(systemName: cat.icon)
                                Text(cat.rawValue)
                            }.tag(cat)
                        }
                    }
                }

                Section(header: Text("Dates & Reminders")) {
                    Toggle("Due Date", isOn: $hasDueDate)
                    if hasDueDate {
                        DatePicker("Select Date", selection: $dueDate, displayedComponents: [.date, .hourAndMinute])
                    }

                    Toggle("Reminder", isOn: $hasReminder)
                    if hasReminder {
                        DatePicker("Select Reminder", selection: $reminder, displayedComponents: [.date, .hourAndMinute])
                    }
                }

                Section(header: Text("Subtasks")) {
                    ForEach(subtasks) { subtask in
                        Text(subtask.title)
                    }
                    .onDelete(perform: deleteSubtask)

                    HStack {
                        TextField("New Subtask", text: $newSubtaskTitle)
                        Button(action: addSubtask) {
                            Image(systemName: "plus.circle.fill")
                        }
                        .disabled(newSubtaskTitle.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                    }
                }
            }
            .navigationTitle(taskToEdit == nil ? "New Task" : "Edit Task")
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Cancel") {
                        presentationMode.wrappedValue.dismiss()
                    }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("Save") {
                        saveTask()
                    }
                    .disabled(title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                }
            }
        }
    }

    private func addSubtask() {
        let trimmed = newSubtaskTitle.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return }

        let newSubtask = Subtask(taskId: taskToEdit?.id ?? UUID(), title: trimmed)
        subtasks.append(newSubtask)
        newSubtaskTitle = ""
    }

    private func deleteSubtask(at offsets: IndexSet) {
        subtasks.remove(atOffsets: offsets)
    }

    private func saveTask() {
        var newTask = taskToEdit ?? AppTask(title: title, category: category)
        newTask.title = title
        newTask.category = category
        newTask.dueDate = hasDueDate ? dueDate : nil
        newTask.reminder = hasReminder ? reminder : nil
        newTask.subtasks = subtasks

        if taskToEdit == nil {
            taskManager.addTask(newTask)
        } else {
            taskManager.updateTask(newTask)
        }

        presentationMode.wrappedValue.dismiss()
    }
}

struct AddEditTaskView_Previews: PreviewProvider {
    static var previews: some View {
        AddEditTaskView().environmentObject(TaskManager())
    }
}
