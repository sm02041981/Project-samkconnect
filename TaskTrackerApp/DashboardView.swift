import SwiftUI
import Charts

struct DashboardView: View {
    @EnvironmentObject var taskManager: TaskManager

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 20) {

                    // Overall Progress Insights
                    VStack(alignment: .leading, spacing: 10) {
                        Text("Insights")
                            .font(.headline)

                        HStack {
                            VStack(alignment: .leading) {
                                Text("Overall Completion")
                                    .font(.subheadline)
                                    .foregroundColor(.secondary)
                                Text("\(Int(taskManager.overallCompletionRate * 100))%")
                                    .font(.title)
                                    .bold()
                            }
                            Spacer()

                            // A simple analysis text based on stats
                            let bestCategory = TaskCategory.allCases.max(by: { taskManager.completionRate(for: $0) < taskManager.completionRate(for: $1) })

                            if let best = bestCategory, taskManager.completionRate(for: best) > 0 {
                                Text("You are doing great in \(best.rawValue)!")
                                    .font(.caption)
                                    .foregroundColor(.green)
                                    .multilineTextAlignment(.trailing)
                            }
                        }
                        .padding()
                        .background(Color(.systemGray6))
                        .cornerRadius(12)
                    }
                    .padding(.horizontal)

                    // Category Distribution (Pie Chart equivalent as Bar for SwiftUI simplicity)
                    VStack(alignment: .leading) {
                        Text("Category Completion Rates")
                            .font(.headline)

                        Chart {
                            ForEach(TaskCategory.allCases) { category in
                                BarMark(
                                    x: .value("Category", category.rawValue),
                                    y: .value("Completion", taskManager.completionRate(for: category) * 100)
                                )
                                .foregroundStyle(by: .value("Category", category.rawValue))
                            }
                        }
                        .frame(height: 200)
                        .padding()
                        .background(Color(.systemGray6))
                        .cornerRadius(12)
                    }
                    .padding(.horizontal)

                    // Daily Logging Trends
                    VStack(alignment: .leading) {
                        Text("Recent Daily Trends")
                            .font(.headline)

                        Chart(taskManager.dailyLogs) { log in
                            LineMark(
                                x: .value("Date", log.date, unit: .day),
                                y: .value("Completion %", log.completionRate * 100)
                            )
                            .symbol(Circle())
                        }
                        .frame(height: 200)
                        .padding()
                        .background(Color(.systemGray6))
                        .cornerRadius(12)
                    }
                    .padding(.horizontal)
                }
                .padding(.vertical)
            }
            .navigationTitle("Dashboard")
        }
    }
}

struct DashboardView_Previews: PreviewProvider {
    static var previews: some View {
        DashboardView().environmentObject(TaskManager())
    }
}
