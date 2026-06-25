import SwiftUI

struct TaskListView: View {
    @EnvironmentObject var taskManager: TaskManager
    @State private var showingAddEditTask = false

    var body: some View {
        NavigationView {
            List {
                ForEach($taskManager.tasks) { $task in
                    TaskRowView(task: $task)
                }
                .onDelete(perform: taskManager.deleteTask)
            }
            .navigationTitle("Tasks")
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: {
                        showingAddEditTask = true
                    }) {
                        Image(systemName: "plus")
                    }
                }
            }
            .sheet(isPresented: $showingAddEditTask) {
                AddEditTaskView()
            }
        }
    }
}

struct TaskRowView: View {
    @Binding var task: AppTask
    @State private var isExpanded = false

    var body: some View {
        VStack(alignment: .leading) {
            HStack {
                Button(action: {
                    task.isDone.toggle()
                }) {
                    Image(systemName: task.isDone ? "checkmark.circle.fill" : "circle")
                        .foregroundColor(task.isDone ? .green : .gray)
                        .font(.title2)
                }
                .buttonStyle(PlainButtonStyle())

                VStack(alignment: .leading) {
                    Text(task.title)
                        .strikethrough(task.isDone)
                        .font(.headline)
                    HStack {
                        Image(systemName: task.category.icon)
                        Text(task.category.rawValue)
                    }
                    .font(.caption)
                    .foregroundColor(.secondary)
                }

                Spacer()

                if !task.subtasks.isEmpty {
                    Button(action: {
                        withAnimation {
                            isExpanded.toggle()
                        }
                    }) {
                        Image(systemName: isExpanded ? "chevron.up" : "chevron.down")
                            .foregroundColor(.gray)
                    }
                    .buttonStyle(PlainButtonStyle())
                }
            }
            .padding(.vertical, 4)

            if isExpanded && !task.subtasks.isEmpty {
                ForEach($task.subtasks) { $subtask in
                    HStack {
                        Button(action: {
                            subtask.isDone.toggle()
                        }) {
                            Image(systemName: subtask.isDone ? "checkmark.circle.fill" : "circle")
                                .foregroundColor(subtask.isDone ? .green : .gray)
                        }
                        .buttonStyle(PlainButtonStyle())

                        Text(subtask.title)
                            .strikethrough(subtask.isDone)
                            .font(.subheadline)
                    }
                    .padding(.leading, 32)
                    .padding(.vertical, 2)
                }
            }
        }
    }
}

struct TaskListView_Previews: PreviewProvider {
    static var previews: some View {
        TaskListView().environmentObject(TaskManager())
    }
}
