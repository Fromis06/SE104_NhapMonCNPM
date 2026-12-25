export const store = {
  user: null,
  catalog: {
    school_years: [],
    classrooms: [],
    subjects: [],
    assignments: [],
  },
  selectedYearId: null,
  activeView: "overview",
  onSessionExpired: null,
};

export function setUser(user) {
  store.user = user;
}

export function setCatalog(catalog) {
  store.catalog = {
    school_years: catalog.school_years || [],
    classrooms: catalog.classrooms || [],
    subjects: catalog.subjects || [],
    assignments: catalog.assignments || [],
  };
  const validCurrent = store.catalog.school_years.some((year) => year.id === store.selectedYearId);
  if (!validCurrent) {
    store.selectedYearId =
      store.catalog.school_years.length > 0 ? store.catalog.school_years[0].id : null;
  }
}

export function resetSessionState() {
  store.user = null;
  store.catalog = {
    school_years: [],
    classrooms: [],
    subjects: [],
    assignments: [],
  };
  store.selectedYearId = null;
  store.activeView = "overview";
}

export function isManager() {
  return store.user !== null && store.user.role === "manager";
}

export function getSelectedYearId() {
  return store.selectedYearId;
}

export function getYearClassrooms(yearId = store.selectedYearId) {
  return store.catalog.classrooms.filter((item) => item.school_year_id === yearId);
}

export function getTeacherClassrooms(yearId = store.selectedYearId) {
  const yearClassrooms = getYearClassrooms(yearId);
  if (isManager()) {
    return yearClassrooms;
  }
  const assignedIds = new Set(store.catalog.assignments.map((item) => item.classroom_id));
  return yearClassrooms.filter((item) => assignedIds.has(item.id));
}

export function getActiveSubjects() {
  return store.catalog.subjects.filter((item) => item.is_active);
}

export function getSubjectsForClassroom(classroomId) {
  const activeSubjects = getActiveSubjects();
  if (isManager()) {
    return activeSubjects;
  }
  const allowedSubjectIds = new Set(
    store.catalog.assignments
      .filter((item) => item.classroom_id === classroomId)
      .map((item) => item.subject_id)
  );
  return activeSubjects.filter((item) => allowedSubjectIds.has(item.id));
}

export function getReportSubjects() {
  if (isManager()) {
    return store.catalog.subjects;
  }
  const allowedIds = new Set(store.catalog.assignments.map((item) => item.subject_id));
  return store.catalog.subjects.filter((item) => allowedIds.has(item.id));
}
