# Ensure PyMySQL can be used as MySQLdb fallback if mysqlclient is not compiled
try:
    import pymysql
    pymysql.version_info = (2, 2, 1, 'final', 0)
    pymysql.install_as_MySQLdb()
except ImportError:
    pass
