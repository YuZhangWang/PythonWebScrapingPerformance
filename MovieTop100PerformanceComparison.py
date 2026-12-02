# @author: YuZhangWang
# @date: 2022-02-13 17:32:16
# @link: https://yuzhang.wang/

from gevent import monkey

monkey.patch_all()

import contextlib  # noqa: E402
import time  # noqa: E402

import gevent  # noqa: E402
import requests  # noqa: E402
from bs4 import BeautifulSoup  # noqa: E402

BaseUrl = "https://www.mtime.com/top/movie/top100/"
RequestHeaders = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    )
}


def FetchHtml(Url: str, Session: requests.Session) -> str:
    """Download one page and fail clearly when the remote server rejects it."""
    Response = Session.get(Url, headers=RequestHeaders, timeout=15)
    Response.raise_for_status()
    Response.encoding = Response.apparent_encoding
    return Response.text


def FetchPageUrls(Session: requests.Session) -> list[str]:
    """Return the main page plus every pagination link found on it."""
    Html = FetchHtml(BaseUrl, Session)
    Page = BeautifulSoup(Html, "html.parser")
    Navigator = Page.find(id="PageNavigator")
    PageLinks = [] if Navigator is None else Navigator.find_all("a")

    UrlList = [BaseUrl]
    for PageLink in PageLinks:
        with contextlib.suppress(KeyError):
            CandidateUrl = PageLink["href"]
            if CandidateUrl not in UrlList:
                UrlList.append(CandidateUrl)
    return UrlList


def FetchMovieNames(Url: str, Session: requests.Session) -> list[str]:
    """Extract all movie names from one top-100 page."""
    Html = FetchHtml(Url, Session)
    Page = BeautifulSoup(Html, "html.parser")
    MovieList = Page.select_one("div.colm div.top_list ul")
    if MovieList is None:
        return []

    MovieNames = []
    for MovieItem in MovieList.find_all("li"):
        NameElement = MovieItem.select_one("div.px14.pb6 a")
        if NameElement is not None:
            MovieNames.append(NameElement.get_text(strip=True))
    return MovieNames


def RunSynchronousCrawler(UrlList: list[str]) -> tuple[list[str], float]:
    """Visit pages sequentially so their runtime can be compared with gevent."""
    Session = requests.Session()
    StartTime = time.perf_counter()
    MovieNames = []
    for Url in UrlList:
        MovieNames.extend(FetchMovieNames(Url, Session))
    return MovieNames, time.perf_counter() - StartTime


def RunAsynchronousCrawler(
    UrlList: list[str],
    WorkerCount: int = 5,
) -> tuple[list[str], float]:
    """Visit pages concurrently while allowing at most WorkerCount active tasks."""
    Session = requests.Session()
    StartTime = time.perf_counter()
    AllTasks = []
    BatchTasks = []
    for Url in UrlList:
        BatchTasks.append(gevent.spawn(FetchMovieNames, Url, Session))
        if len(BatchTasks) >= WorkerCount:
            gevent.joinall(BatchTasks)
            AllTasks.extend(BatchTasks)
            BatchTasks = []
    if BatchTasks:
        gevent.joinall(BatchTasks)
        AllTasks.extend(BatchTasks)

    MovieNames = []
    for Task in AllTasks:
        MovieNames.extend(Task.value or [])
    return MovieNames, time.perf_counter() - StartTime


if __name__ == "__main__":
    HttpSession = requests.Session()
    TryPageUrlList = FetchPageUrls(HttpSession)

    SynchronousNames, SynchronousSeconds = RunSynchronousCrawler(TryPageUrlList)
    AsynchronousNames, AsynchronousSeconds = RunAsynchronousCrawler(TryPageUrlList)

    print(f"同步爬虫抓取 {len(SynchronousNames)} 条，用时 {SynchronousSeconds:.2f} 秒")
    print(f"异步爬虫抓取 {len(AsynchronousNames)} 条，用时 {AsynchronousSeconds:.2f} 秒")
