import SwiftUI

struct DailyLogView: View {
    @EnvironmentObject var taskManager: TaskManager
    @State private var showingConfirmation = false

    var body: some View {
        NavigationView {
            VStack {
                Text("End of Day Checklist")
                    .font(.largeTitle)
                    .padding(.top)

                Text("Mark off what you completed today!")
                    .foregroundColor(.secondary)
                    .padding(.bottom)

                List {
                    ForEach($taskManager.tasks) { $task in
                        HStack {
                            Text(task.title)
                            Spacer()
                            Button(action: {
                                task.isDone.toggle()
                            }) {
                                Image(systemName: task.isDone ? "checkmark.circle.fill" : "circle")
                                    .foregroundColor(task.isDone ? .green : .gray)
                                    .font(.title2)
                            }
                            .buttonStyle(PlainButtonStyle())
                        }
                    }
                }

                Button(action: {
                    showingConfirmation = true
                }) {
                    Text("Submit Daily Log")
                        .font(.headline)
                        .foregroundColor(.white)
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(Color.blue)
                        .cornerRadius(12)
                }
                .padding()
                .alert(isPresented: $showingConfirmation) {
                    Alert(
                        title: Text("Log Submitted"),
                        message: Text("Your progress for today has been saved!"),
                        dismissButton: .default(Text("OK")) {
                            taskManager.logDailyCompletion()
                        }
                    )
                }
            }
            .navigationTitle("Daily Log")
            .navigationBarTitleDisplayMode(.inline)
        }
    }
}

struct DailyLogView_Previews: PreviewProvider {
    static var previews: some View {
        DailyLogView().environmentObject(TaskManager())
    }
}
